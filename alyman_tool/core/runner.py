"""
Command runner for ALYMAN Service Tool.

Locates and executes the real `adb` and `fastboot` binaries. It searches, in
order: a bundled ./platform-tools folder next to the app, then the system PATH.
Every command is a genuine subprocess call — nothing here is simulated.

Running processes are tracked so a STOP action can actually terminate an
in-flight operation (e.g. a long fastboot flash), not just log that it did.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
from dataclasses import dataclass
from pathlib import Path


# When frozen by PyInstaller, __file__ lives in a temp extraction dir, so the
# app's real location (where a user drops platform-tools next to the .exe) is
# the executable's own folder. Otherwise use the source tree root.
if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent.parent
BUNDLED_TOOLS = APP_DIR / "platform-tools"

# Live subprocesses, so cancel_all() can terminate an operation in progress.
_active_procs: set[subprocess.Popen] = set()
_lock = threading.Lock()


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
    """Run a tool (adb/fastboot) with args. Returns a CmdResult, never raises.

    The process is registered in _active_procs while it runs so cancel_all()
    can terminate it (used by the STOP button).
    """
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
    creationflags = 0
    if sys.platform.startswith("win"):
        creationflags = 0x08000000  # CREATE_NO_WINDOW

    try:
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.DEVNULL,   # windowed (no-console) exe has no valid stdin
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=creationflags,
        )
    except Exception as exc:  # pragma: no cover - defensive
        return CmdResult(False, "", f"Failed to run {name}: {exc}", 1)

    with _lock:
        _active_procs.add(proc)
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
        return CmdResult(
            ok=(proc.returncode == 0),
            stdout=stdout,
            stderr=stderr,
            code=proc.returncode,
        )
    except subprocess.TimeoutExpired:
        proc.kill()
        try:
            proc.communicate(timeout=5)
        except Exception:
            pass
        return CmdResult(False, "", f"Command timed out after {timeout}s.", 124)
    except Exception as exc:  # pragma: no cover - defensive
        return CmdResult(False, "", f"Failed to run {name}: {exc}", 1)
    finally:
        with _lock:
            _active_procs.discard(proc)


def cancel_all() -> int:
    """Terminate every running tool process. Returns how many were signalled.

    Called by the STOP button so a user can actually halt an in-flight
    operation instead of only being told it stopped.
    """
    with _lock:
        procs = list(_active_procs)
    signalled = 0
    for p in procs:
        if p.poll() is None:
            try:
                p.terminate()
                signalled += 1
            except Exception:
                try:
                    p.kill()
                    signalled += 1
                except Exception:
                    pass
    return signalled


def active_count() -> int:
    with _lock:
        return sum(1 for p in _active_procs if p.poll() is None)


def raw_command_string(name: str, args: list[str]) -> str:
    tool = find_tool(name) or name
    return " ".join([tool] + args)
