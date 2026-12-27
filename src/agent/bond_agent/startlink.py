# bond://start: lets the button in the dashboard start the agent (Windows only for now)

import contextlib
import subprocess
import sys

KEY = r"Software\Classes\bond"  # of the current user, no administrator needed


def command() -> str:
    # Any site can open the link, so nothing of it is passed on: there is no %1 and no shell.
    # -P: the browser chooses the folder, Python must not import modules from it.
    return subprocess.list2cmdline([sys.executable, "-P", "-m", "bond_agent", "open"])


def register() -> None:
    import winreg

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY) as key:
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, "URL:BOND")
        winreg.SetValueEx(key, "URL Protocol", 0, winreg.REG_SZ, "")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY + r"\shell\open\command") as key:
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, command())


def unregister() -> None:
    import winreg

    for part in (r"\shell\open\command", r"\shell\open", r"\shell", ""):
        with contextlib.suppress(FileNotFoundError):
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, KEY + part)
