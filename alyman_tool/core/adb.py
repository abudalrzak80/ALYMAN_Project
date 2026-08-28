"""Real ADB operations built on top of runner.run('adb', ...)."""
from __future__ import annotations

import time
from dataclasses import dataclass
from .runner import run, tool_available


@dataclass
class AdbDevice:
    serial: str
    state: str  # device / unauthorized / offline / recovery / sideload
    model: str = ""


def available() -> bool:
    return tool_available("adb")


def version() -> str:
    res = run("adb", ["version"], timeout=15)
    return res.stdout.strip().splitlines()[0] if res.ok and res.stdout.strip() else ""


def start_server():
    return run("adb", ["start-server"], timeout=20)


def kill_server():
    return run("adb", ["kill-server"], timeout=20)


def _parse_devices(stdout: str) -> list[AdbDevice]:
    devices: list[AdbDevice] = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line or line.startswith("List of devices"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        serial, state = parts[0], parts[1]
        model = ""
        for token in parts[2:]:
            if token.startswith("model:"):
                model = token.split(":", 1)[1]
        devices.append(AdbDevice(serial=serial, state=state, model=model))
    return devices


def list_devices() -> list[AdbDevice]:
    """Parse `adb devices -l` into structured device records."""
    res = run("adb", ["devices", "-l"], timeout=20)
    return _parse_devices(res.stdout) if res.ok else []


def scan(reset_server: bool = True) -> dict:
    """Scan for devices, returning parsed devices plus the raw adb output.

    Resets the adb server first (kill + start) to clear a stale or
    version-mismatched server left by another tool (e.g. DFT Pro) holding
    port 5037 — a common reason a connected phone is not seen. Then polls a
    few times, since a device can briefly appear 'offline' right after the
    server starts before becoming ready.

    The raw text lets the UI show exactly what adb saw (e.g. 'unauthorized',
    'offline', or nothing) so the tech can diagnose connection issues.
    """
    if reset_server:
        kill_server()
    start_server()

    devices: list[AdbDevice] = []
    raw = ""
    for attempt in range(4):
        res = run("adb", ["devices", "-l"], timeout=20)
        raw = res.text
        devices = _parse_devices(res.stdout) if res.ok else []
        if any(d.state == "device" for d in devices):
            break
        # A device present but 'offline'/'unauthorized', or none yet: wait & retry.
        time.sleep(1.0)
    return {
        "devices": devices,
        "raw": raw,
        "ok": bool(devices),
        "adb_version": version(),
    }


def getprop(serial: str, prop: str) -> str:
    res = run("adb", ["-s", serial, "shell", "getprop", prop], timeout=15)
    return res.stdout.strip() if res.ok else ""


def read_info(serial: str) -> dict[str, str]:
    """Read a full identity block from a connected, authorized device."""
    props = {
        "Brand": "ro.product.brand",
        "Manufacturer": "ro.product.manufacturer",
        "Model": "ro.product.model",
        "Device": "ro.product.device",
        "Android Version": "ro.build.version.release",
        "SDK / API": "ro.build.version.sdk",
        "Security Patch": "ro.build.version.security_patch",
        "Build ID": "ro.build.display.id",
        "Fingerprint": "ro.build.fingerprint",
        "CPU ABI": "ro.product.cpu.abi",
        "Hardware / SoC": "ro.hardware",
        "Serial (prop)": "ro.serialno",
        "Baseband": "gsm.version.baseband",
        "Bootloader": "ro.bootloader",
        "Encryption State": "ro.crypto.state",
    }
    info: dict[str, str] = {"ADB Serial": serial}
    for label, prop in props.items():
        info[label] = getprop(serial, prop) or "-"
    # IMEI (read-only). Works on many devices via telephony service.
    imei = _read_imei(serial)
    if imei:
        info["IMEI"] = imei
    return info


def _read_imei(serial: str) -> str:
    res = run(
        "adb",
        ["-s", serial, "shell", "service", "call", "iphonesubinfo", "1"],
        timeout=15,
    )
    if not res.ok:
        return ""
    # Parse hex chunks from the parcel dump into the IMEI digits.
    digits = ""
    for line in res.stdout.splitlines():
        if "'" in line:
            chunk = line.split("'")[1]
            for ch in chunk:
                if ch.isdigit():
                    digits += ch
    return digits[:15] if len(digits) >= 15 else digits


def reboot(serial: str, mode: str = "") -> object:
    """mode: '' (system), 'recovery', 'bootloader', 'sideload', 'fastboot', 'edl'."""
    args = ["-s", serial, "reboot"]
    if mode:
        args.append(mode)
    return run("adb", args, timeout=20)


def screenshot(serial: str, out_path: str) -> object:
    # Capture on-device, then pull to the PC.
    cap = run("adb", ["-s", serial, "shell", "screencap", "-p", "/sdcard/_alyman_shot.png"], timeout=30)
    if not cap.ok:
        return cap
    pull = run("adb", ["-s", serial, "pull", "/sdcard/_alyman_shot.png", out_path], timeout=30)
    run("adb", ["-s", serial, "shell", "rm", "/sdcard/_alyman_shot.png"], timeout=15)
    return pull


def install_apk(serial: str, apk_path: str) -> object:
    return run("adb", ["-s", serial, "install", "-r", apk_path], timeout=180)


def sideload(serial: str, zip_path: str) -> object:
    return run("adb", ["-s", serial, "sideload", zip_path], timeout=1800)


def logcat_dump(serial: str, lines: int = 400) -> object:
    return run("adb", ["-s", serial, "logcat", "-d", "-t", str(lines)], timeout=30)


def shell(serial: str, command: str) -> object:
    return run("adb", ["-s", serial, "shell"] + command.split(), timeout=60)


def factory_reset_recovery(serial: str) -> object:
    """Official wipe path: boot to recovery (user confirms wipe on device)."""
    return reboot(serial, "recovery")
