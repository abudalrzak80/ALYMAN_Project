"""Real Fastboot operations built on runner.run('fastboot', ...)."""
from __future__ import annotations

from dataclasses import dataclass
from .runner import run, tool_available


@dataclass
class FastbootDevice:
    serial: str
    state: str  # fastboot / fastbootd


def available() -> bool:
    return tool_available("fastboot")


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


def getvar_all() -> object:
    # fastboot writes getvar output to stderr by design.
    return run("fastboot", ["getvar", "all"], timeout=30)


def getvar(name: str) -> object:
    return run("fastboot", ["getvar", name], timeout=15)


def flash(partition: str, image_path: str) -> object:
    return run("fastboot", ["flash", partition, image_path], timeout=1800)


def erase(partition: str) -> object:
    return run("fastboot", ["erase", partition], timeout=120)


def boot_image(image_path: str) -> object:
    return run("fastboot", ["boot", image_path], timeout=120)


def reboot(target: str = "") -> object:
    """target: '' (system), 'bootloader', 'recovery', 'fastboot'."""
    args = ["reboot"]
    if target:
        args.append(target)
    return run("fastboot", args, timeout=60)


def unlock_bootloader() -> object:
    """Official OEM unlock. Wipes data. User must confirm on device."""
    return run("fastboot", ["flashing", "unlock"], timeout=60)


def lock_bootloader() -> object:
    return run("fastboot", ["flashing", "lock"], timeout=60)


def oem_unlock() -> object:
    """Legacy command for older devices."""
    return run("fastboot", ["oem", "unlock"], timeout=60)


def set_active(slot: str) -> object:
    return run("fastboot", ["--set-active=" + slot], timeout=30)
