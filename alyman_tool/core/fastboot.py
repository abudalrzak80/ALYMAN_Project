"""Real Fastboot operations built on runner.run('fastboot', ...).

Every operation accepts an optional `serial` so that, when several devices are
on the bench, the command is scoped with `-s <serial>` instead of being sent to
whichever single device the CLI happens to see (or failing as ambiguous).
"""
from __future__ import annotations

from dataclasses import dataclass
from .runner import run, tool_available


@dataclass
class FastbootDevice:
    serial: str
    state: str  # fastboot / fastbootd


def available() -> bool:
    return tool_available("fastboot")


def _target(serial: str | None) -> list[str]:
    return ["-s", serial] if serial else []


def list_devices() -> list[FastbootDevice]:
    res = run("fastboot", ["devices"], timeout=15)
    out: list[FastbootDevice] = []
    if not res.ok:
        return out
    for line in res.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 2:
            out.append(FastbootDevice(serial=parts[0], state=parts[1]))
        elif len(parts) == 1:
            out.append(FastbootDevice(serial=parts[0], state="fastboot"))
    return out


def getvar_all(serial: str | None = None) -> object:
    # fastboot writes getvar output to stderr by design.
    return run("fastboot", _target(serial) + ["getvar", "all"], timeout=30)


def getvar(name: str, serial: str | None = None) -> object:
    return run("fastboot", _target(serial) + ["getvar", name], timeout=15)


def flash(partition: str, image_path: str, serial: str | None = None) -> object:
    return run("fastboot", _target(serial) + ["flash", partition, image_path], timeout=1800)


def erase(partition: str, serial: str | None = None) -> object:
    return run("fastboot", _target(serial) + ["erase", partition], timeout=120)


def boot_image(image_path: str, serial: str | None = None) -> object:
    return run("fastboot", _target(serial) + ["boot", image_path], timeout=120)


def reboot(target: str = "", serial: str | None = None) -> object:
    """target: '' (system), 'bootloader', 'recovery', 'fastboot'."""
    args = _target(serial) + ["reboot"]
    if target:
        args.append(target)
    return run("fastboot", args, timeout=60)


def unlock_bootloader(serial: str | None = None) -> object:
    """Official OEM unlock. Wipes data. User must confirm on device."""
    return run("fastboot", _target(serial) + ["flashing", "unlock"], timeout=60)


def lock_bootloader(serial: str | None = None) -> object:
    return run("fastboot", _target(serial) + ["flashing", "lock"], timeout=60)


def oem_unlock(serial: str | None = None) -> object:
    """Legacy command for older devices."""
    return run("fastboot", _target(serial) + ["oem", "unlock"], timeout=60)


def set_active(slot: str, serial: str | None = None) -> object:
    return run("fastboot", _target(serial) + ["--set-active=" + slot], timeout=30)
