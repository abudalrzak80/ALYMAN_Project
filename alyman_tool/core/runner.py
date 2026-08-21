"""
Command runner for ALYMAN Service Tool.

Locates and executes the real `adb` and `fastboot` binaries. It searches, in
order: a bundled ./platform-tools folder next to the app, then the system PATH.
Every command is a genuine subprocess call — nothing here is simulated.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


APP_DIR = Path(__file__).resolve().parent.parent
BUNDLED_TOOLS = APP_DIR / "platform-tools"


@dataclass
class CmdResult:
    ok: bool
    stdout: str
    stderr: str
    code: int

    @property
    def text(self) -> str:
        out = (self.stdout or "").strip()
        err = (self.stderr or "").strip()
        if out and err:
            return f"{out}\n{err}"
        return out or err


def _exe(name: str) -> str:
    """Return the executable name for the current platform."""
    if sys.platform.startswith("win"):
        return f"{name}.exe"
    return name


def find_tool(name: str) -> str | None:
    """Locate adb/fastboot: bundled folder first, then system PATH."""
    bundled = BUNDLED_TOOLS / _exe(name)
    if bundled.is_file():
        return str(bundled)
    found = shutil.which(name)
    return found


def tool_available(name: str) -> bool:
    return find_tool(name) is not None


def run(name: str, args: list[str], timeout: int = 60) -> CmdResult:
    """Run a tool (adb/fastboot) with args. Returns a CmdResult, never raises."""
    tool = find_tool(name)
    if not tool:
        return CmdResult(
            ok=False,
            stdout="",
            stderr=(
                f"'{name}' was not found. Put platform-tools next to the app "
                f"or add it to PATH."
            ),
            code=127,
        )
    cmd = [tool] + args
    try:
        # CREATE_NO_WINDOW on Windows keeps console popups from flashing.
        creationflags = 0
        if sys.platform.startswith("win"):
            creationflags = 0x08000000  # CREATE_NO_WINDOW
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=creationflags,
        )
        return CmdResult(
            ok=(proc.returncode == 0),
            stdout=proc.stdout,
            stderr=proc.stderr,
            code=proc.returncode,
        )
    except subprocess.TimeoutExpired:
        return CmdResult(False, "", f"Command timed out after {timeout}s.", 124)
    except Exception as exc:  # pragma: no cover - defensive
        return CmdResult(False, "", f"Failed to run {name}: {exc}", 1)


def raw_command_string(name: str, args: list[str]) -> str:
    tool = find_tool(name) or name
    return " ".join([tool] + args)
