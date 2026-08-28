"""Serial / EDL port detection (read-only diagnostics)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PortInfo:
    device: str
    description: str
    is_edl: bool = False
    is_diag: bool = False


def list_ports() -> list[PortInfo]:
    """Enumerate serial ports and flag Qualcomm EDL (9008) / DIAG interfaces.

    Uses pyserial when available; returns an empty list otherwise so the UI
    can prompt the tech to install it.
    """
    try:
        from serial.tools import list_ports as lp  # type: ignore
    except Exception:
        return []

    ports: list[PortInfo] = []
    for p in lp.comports():
        desc = (p.description or "") + " " + (getattr(p, "hwid", "") or "")
        low = desc.lower()
        is_edl = ("9008" in desc) or ("qdloader" in low) or ("qualcomm hs-usb" in low and "9008" in desc)
        is_diag = ("9006" in desc) or ("diag" in low) or ("modem" in low)
        ports.append(
            PortInfo(
                device=p.device,
                description=(p.description or "Unknown"),
                is_edl=is_edl,
                is_diag=is_diag,
            )
        )
    return ports


def pyserial_available() -> bool:
    try:
        import serial  # noqa: F401
        return True
    except Exception:
        return False
