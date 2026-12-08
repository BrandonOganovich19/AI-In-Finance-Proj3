"""Save your Purdue GenAI Studio key as a Windows USER environment variable, GENAI_API_KEY.

The key is typed into a hidden prompt (getpass): it is not echoed, printed, logged, or written
to any file in this repository. Windows only. Run:

    .\\.venv\\Scripts\\python.exe scripts\\set_genai_key.py

New terminals and apps see the variable; already-open ones do not.
"""
import ctypes
import getpass
import sys

if sys.platform != "win32":
    sys.exit("Windows only. On macOS/Linux, add  export GENAI_API_KEY=...  to your shell profile instead.")

import winreg  # noqa: E402  (Windows-only module)

import re  # noqa: E402

print("Tip: nothing appears while you paste (the input is hidden). Paste once with a RIGHT-CLICK, then press Enter.")
key = getpass.getpass("Paste your GenAI Studio key (input is hidden), then press Enter: ").strip()
if not key:
    sys.exit("Nothing was entered; GENAI_API_KEY was not changed.")
if not re.fullmatch(r"sk-[A-Za-z0-9._-]{20,}", key):
    sys.exit(f"That does not look like a GenAI Studio key (expected 'sk-' followed by letters and digits; got "
             f"{len(key)} characters{', including control characters' if any(ord(c) < 32 for c in key) else ''}). "
             "GENAI_API_KEY was not changed. If Ctrl+V did not paste, try right-click.")
with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_SET_VALUE) as env:
    winreg.SetValueEx(env, "GENAI_API_KEY", 0, winreg.REG_SZ, key)
del key
# Tell running programs that the environment changed (same as Windows' own settings dialog does).
HWND_BROADCAST, WM_SETTINGCHANGE, SMTO_ABORTIFHUNG = 0xFFFF, 0x001A, 0x0002
ctypes.windll.user32.SendMessageTimeoutW(HWND_BROADCAST, WM_SETTINGCHANGE, 0, "Environment",
                                         SMTO_ABORTIFHUNG, 5000, ctypes.byref(ctypes.c_ulong()))
print("Saved GENAI_API_KEY for your Windows user. New terminals and apps will see it.")
