# bond://start?user=...: lets the button in the dashboard start the agent (Windows only for now)

import contextlib
import re
import subprocess
import sys

KEY = r"Software\Classes\bond"  # of the current user, no administrator needed
_LINK = re.compile(r"bond://start/?(?:\?user=(u_[0-9a-f]{8,64}))?")


class WrongLink(ValueError):
    pass


def asked_user(url: str) -> str | None:
    """Any site can open the link, so only the account ID is read and everything else is refused."""
    match = _LINK.fullmatch(url)
    if not match:
        raise WrongLink
    return match[1]


def command() -> str:
    # No shell in between. -P: the browser chooses the folder, Python must not import from it.
    return subprocess.list2cmdline([sys.executable, "-P", "-m", "bond_agent", "open"]) + ' "%1"'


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
