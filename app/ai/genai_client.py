"""Purdue GenAI Studio client: key handling, model check, rate limit, retries.

- The key is read ONLY from the environment variable GENAI_API_KEY. It is never logged,
  printed, written to a file or included in an error message.
- Rate limit: Purdue allows 20 requests per minute per user; this client allows at most
  RATE_LIMIT requests in any 60-second window (one shared limiter per process).
- The API can return a JSON null (or a body without choices) instead of an HTTP error.
  Every response is checked before choices are read; failures are retried with exponential
  backoff and jitter, never in a tight loop.

Standard library only (urllib), so no extra dependency.
"""
from __future__ import annotations

import json
import os
import random
import threading
import time
from collections import deque
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "https://genai.rcac.purdue.edu/api"
CHAT_URL = f"{BASE_URL}/chat/completions"
MODELS_URL = f"{BASE_URL}/models"
MODEL = "gemma4:26b-a4b"
KEY_ENV = "GENAI_API_KEY"
RATE_LIMIT = 18          # requests per 60 s; Purdue's limit is 20, two kept in reserve
WINDOW_S = 60.0
TIMEOUT_S = 120
RETRYABLE_HTTP = {408, 409, 425, 429, 500, 502, 503, 504}


class GenAIError(RuntimeError):
    """Any failure talking to GenAI Studio. Messages never contain the key."""


class MissingKeyError(GenAIError):
    pass


class ModelUnavailableError(GenAIError):
    pass


def get_key() -> str:
    key = os.environ.get(KEY_ENV, "").strip()
    if not key:
        raise MissingKeyError(
            f"{KEY_ENV} is not set. Set it as a user environment variable (see README), restart the "
            "terminal or app, or use AI mode 'off', 'cached' or 'manual'.")
    return key


class RateLimiter:
    """Sliding-window limiter: blocks until a request may be sent."""

    def __init__(self, limit: int = RATE_LIMIT, window: float = WINDOW_S, clock=time.monotonic, sleep=time.sleep):
        self.limit, self.window, self.clock, self.sleep = limit, window, clock, sleep
        self.sent: deque[float] = deque()
        self.lock = threading.Lock()

    def wait(self) -> float:
        """Returns the seconds waited."""
        waited = 0.0
        while True:
            with self.lock:
                now = self.clock()
                while self.sent and now - self.sent[0] >= self.window:
                    self.sent.popleft()
                if len(self.sent) < self.limit:
                    self.sent.append(now)
                    return waited
                pause = self.window - (now - self.sent[0]) + 0.05
            self.sleep(pause)
            waited += pause


LIMITER = RateLimiter()


def _request(url: str, key: str, payload: dict | None = None, timeout: float = TIMEOUT_S):
    """One HTTP call. Returns the parsed JSON body (which may be None)."""
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = Request(url, data=data, method="POST" if payload is not None else "GET",
                  headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                           "Accept": "application/json"})
    with urlopen(req, timeout=timeout) as resp:
        body = resp.read()
    return json.loads(body) if body.strip() else None


def _redact(text: str, key: str) -> str:
    return text.replace(key, "[REDACTED]") if key else text


def list_models(key: str | None = None, limiter: RateLimiter = LIMITER) -> list[str]:
    key = key or get_key()
    limiter.wait()
    try:
        body = _request(MODELS_URL, key, timeout=30)
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise GenAIError(f"GenAI Studio refused the key (HTTP {exc.code}). Check GENAI_API_KEY.") from None
        raise GenAIError(f"Model list failed: HTTP {exc.code}.") from None
    except (URLError, TimeoutError, OSError) as exc:
        raise GenAIError(_redact(f"Could not reach GenAI Studio: {exc}", key)) from None
    if not isinstance(body, dict) or not isinstance(body.get("data"), list):
        raise GenAIError("Model list response was empty or malformed.")
    return [m.get("id") for m in body["data"] if isinstance(m, dict) and m.get("id")]


def check_model_access(model: str = MODEL, key: str | None = None) -> None:
    """Startup check: fail with a clear message if this key cannot use the model."""
    ids = list_models(key)
    if model not in ids:
        near = [i for i in ids if i.split(":")[0] == model.split(":")[0]]
        raise ModelUnavailableError(
            f"Model '{model}' is not available to this key. "
            + (f"Similar models available: {', '.join(near)}." if near else f"{len(ids)} other models are available."))


def chat(messages: list[dict], model: str = MODEL, key: str | None = None, temperature: float = 0.0,
         max_attempts: int = 5, base_delay: float = 2.0, limiter: RateLimiter = LIMITER,
         request=_request, sleep=time.sleep) -> dict:
    """Send one chat completion. Returns {"content", "model", "attempts", "raw"}.

    Retries (exponential backoff with jitter: about 2, 4, 8, 16 s) on: JSON null, a body
    without choices or content, retryable HTTP codes, timeouts and network errors.
    Does not retry 400/401/403/404: those will not fix themselves."""
    key = key or get_key()
    payload = {"model": model, "messages": messages, "temperature": temperature, "stream": False}
    last_problem = "no attempt made"
    for attempt in range(1, max_attempts + 1):
        limiter.wait()
        try:
            body = request(CHAT_URL, key, payload)
        except HTTPError as exc:
            if exc.code not in RETRYABLE_HTTP:
                raise GenAIError(f"GenAI Studio returned HTTP {exc.code}; not retried.") from None
            last_problem = f"HTTP {exc.code}"
        except (URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            last_problem = _redact(f"{type(exc).__name__}: {exc}", key)
        else:
            if body is None:
                last_problem = "response was JSON null"
            elif not isinstance(body, dict) or not body.get("choices"):
                last_problem = "response had no choices"
            else:
                choice = body["choices"][0] or {}
                content = (choice.get("message") or {}).get("content")
                if isinstance(content, str) and content.strip():
                    return {"content": content, "model": body.get("model", model), "attempts": attempt,
                            "raw": body}
                last_problem = "response had empty content"
        if attempt < max_attempts:
            sleep(base_delay * 2 ** (attempt - 1) * (1 + random.random() * 0.25))
    raise GenAIError(f"GenAI Studio failed after {max_attempts} attempts; last problem: {last_problem}.")
