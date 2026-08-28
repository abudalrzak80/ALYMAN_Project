"""ALYMAN Service Tool — main window (DFT-style tabbed servicing UI)."""
from __future__ import annotations

import datetime
import os

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QComboBox, QFileDialog, QGridLayout, QGroupBox, QHBoxLayout, QInputDialog,
    QLabel, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton,
    QScrollArea, QTabWidget, QVBoxLayout, QWidget,
)

from core import adb, fastboot, ports, runner
from core.data import BRANDS, DIAL_CODES, REBOOT_TARGETS
from .theme import STYLE
from .worker import Worker


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ALYMAN Service Tool")
        self.setMinimumSize(1180, 760)
        self.setStyleSheet(STYLE)
        self._workers: list[Worker] = []
        self._current_serial: str | None = None
        self._current_fb_serial: str | None = None

        root = QWidget()
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._build_header())
        body = QHBoxLayout()
        body.setContentsMargins(12, 12, 12, 12)
        body.setSpacing(12)
        body.addWidget(self._build_left_panel(), 3)
        body.addWidget(self._build_center_panel(), 6)
        body.addWidget(self._build_right_panel(), 4)
        body_w = QWidget()
        body_w.setLayout(body)
        outer.addWidget(body_w, 1)

        self._build_statusbar()
        self.log("ALYMAN Service Tool ready.")
        self._check_tools()

    # ----------------------------------------------------------------- header
    def _build_header(self) -> QWidget:
        header = QWidget()
        header.setObjectName("Header")
        header.setFixedHeight(64)
        lay = QHBoxLayout(header)
        lay.setContentsMargins(18, 8, 18, 8)

        title_box = QVBoxLayout()
        title_box.setSpacing(0)
        brand = QLabel("ALYMAN Service Tool")
        brand.setObjectName("Brand")
        sub = QLabel("Professional flashing • repair • diagnostics")
        sub.setObjectName("BrandSub")
        title_box.addWidget(brand)
        title_box.addWidget(sub)
        lay.addLayout(title_box)
        lay.addStretch(1)

        self.btn_scan_adb = QPushButton("Scan ADB")
        self.btn_scan_adb.setObjectName("Primary")
        self.btn_scan_adb.clicked.connect(self.scan_adb)
        self.btn_scan_fb = QPushButton("Scan Fastboot")
        self.btn_scan_fb.clicked.connect(self.scan_fastboot)
        self.btn_scan_port = QPushButton("Scan PORT")
        self.btn_scan_port.clicked.connect(self.scan_ports)
        self.btn_stop = QPushButton("STOP")
        self.btn_stop.setObjectName("Danger")
        self.btn_stop.clicked.connect(self.stop_servers)
        for b in (self.btn_scan_adb, self.btn_scan_fb, self.btn_scan_port, self.btn_stop):
            lay.addWidget(b)
        return header

    # ------------------------------------------------------------- left panel
    def _build_left_panel(self) -> QWidget:
        wrap = QGroupBox("Connected Device")
        v = QVBoxLayout(wrap)

        self.device_combo = QComboBox()
        self.device_combo.currentIndexChanged.connect(self._on_device_changed)
        v.addWidget(QLabel("Target device:"))
        v.addWidget(self.device_combo)

        self.device_state = QLabel("No device")
        self.device_state.setObjectName("StatusBad")
        v.addWidget(self.device_state)

        # Fastboot devices are enumerated separately from ADB; keep a distinct
        # target so flash/erase actions are scoped to the right handset.
        self.fb_combo = QComboBox()
        self.fb_combo.currentIndexChanged.connect(self._on_fb_changed)
        v.addWidget(QLabel("Fastboot device:"))
        v.addWidget(self.fb_combo)

        self.fb_state = QLabel("No fastboot device")
        self.fb_state.setObjectName("StatusBad")
        self.fb_state.setStyleSheet("color:#e5484d;font-weight:700;")
        v.addWidget(self.fb_state)

        # Dial codes reference (scrollable).
        v.addWidget(self._section_label("Diagnostic Dial Codes"))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        il = QVBoxLayout(inner)
        il.setSpacing(4)
        for brand, codes in DIAL_CODES.items():
            b = QLabel(brand)
            b.setStyleSheet("color:#2f7bf6;font-weight:800;margin-top:6px;")
            il.addWidget(b)
            for name, code in codes:
                lbl = QLabel(f"• {name}: <code>{code}</code>")
                lbl.setTextFormat(Qt.RichText)
                lbl.setWordWrap(True)
                lbl.setStyleSheet("color:#c4cee0;")
                il.addWidget(lbl)
        il.addStretch(1)
        scroll.setWidget(inner)
        v.addWidget(scroll, 1)
        return wrap

    # ----------------------------------------------------------- center panel
    def _build_center_panel(self) -> QWidget:
        tabs = QTabWidget()
        # Brand tabs replicate the reference layout; each shares the service set.
        for brand in BRANDS:
            tabs.addTab(self._brand_tab(brand), brand)
        return tabs

    def _brand_tab(self, brand: str) -> QWidget:
        w = QWidget()
        outer = QVBoxLayout(w)

        warn = QLabel(
            "⚠  Legal note: IMEI modification is illegal and is NOT provided. "
            "FRP / account-lock removal must only be done on devices you own or "
            "are authorized to service — use the official Factory Reset path."
        )
        warn.setObjectName("Warn")
        warn.setWordWrap(True)
        outer.addWidget(warn)

        grid = QGridLayout()
        grid.setSpacing(10)

        # ---- Info & Diagnostics
        info_box = QGroupBox("Info & Diagnostics")
        ig = QGridLayout(info_box)
        self._btn(ig, 0, 0, "Read Info [ADB]", self.read_info_adb, primary=True)
        self._btn(ig, 0, 1, "Read Fastboot Vars", self.read_fastboot_vars)
        self._btn(ig, 1, 0, "Logcat Dump", self.logcat_dump)
        self._btn(ig, 1, 1, "Screenshot", self.take_screenshot)
        self._btn(ig, 2, 0, "Run Shell Command", self.run_shell)
        self._btn(ig, 2, 1, "Detect EDL Port (9008)", self.scan_ports)
        grid.addWidget(info_box, 0, 0)

        # ---- Reboot Options
        reboot_box = QGroupBox("Reboot Options")
        rg = QGridLayout(reboot_box)
        r = c = 0
        for label, mode in REBOOT_TARGETS:
            self._btn(rg, r, c, label, lambda _=False, m=mode: self.reboot_to(m))
            c += 1
            if c > 1:
                c = 0
                r += 1
        grid.addWidget(reboot_box, 0, 1)

        # ---- Flashing (Fastboot)
        flash_box = QGroupBox("Flashing (Fastboot)")
        fg = QGridLayout(flash_box)
        self._btn(fg, 0, 0, "Flash Partition (img)", self.flash_partition, primary=True)
        self._btn(fg, 0, 1, "Boot Image (temp)", self.boot_image)
        self._btn(fg, 1, 0, "Erase Partition", self.erase_partition, danger=True)
        self._btn(fg, 1, 1, "Set Active Slot", self.set_active_slot)
        self._btn(fg, 2, 0, "ADB Sideload (zip)", self.sideload_zip)
        self._btn(fg, 2, 1, "Install APK", self.install_apk)
        grid.addWidget(flash_box, 1, 0)

        # ---- Bootloader & Reset
        bl_box = QGroupBox("Bootloader & Reset")
        bg = QGridLayout(bl_box)
        self._btn(bg, 0, 0, "Unlock Bootloader (OEM)", self.unlock_bl, danger=True)
        self._btn(bg, 0, 1, "Lock Bootloader", self.lock_bl, danger=True)
        self._btn(bg, 1, 0, "Factory Reset (official)", self.factory_reset)
        self._btn(bg, 1, 1, "FRP / Account Info", self.frp_info)
        grid.addWidget(bl_box, 1, 1)

        outer.addLayout(grid)
        outer.addStretch(1)
        return w

    # ------------------------------------------------------------ right panel
    def _build_right_panel(self) -> QWidget:
        wrap = QGroupBox("Operation Log")
        v = QVBoxLayout(wrap)
        self.console = QPlainTextEdit()
        self.console.setReadOnly(True)
        v.addWidget(self.console, 1)

        row = QHBoxLayout()
        clear = QPushButton("Clear")
        clear.setObjectName("Ghost")
        clear.clicked.connect(lambda: self.console.clear())
        save = QPushButton("Save Log")
        save.clicked.connect(self.save_log)
        row.addWidget(clear)
        row.addWidget(save)
        v.addLayout(row)
        return wrap

    def _build_statusbar(self):
        sb = self.statusBar()
        sb.setObjectName("StatusBar")
        self.tools_status = QLabel("")
        sb.addPermanentWidget(self.tools_status)
        sb.showMessage("Ready")

    # ---------------------------------------------------------------- helpers
    def _section_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("SectionTitle")
        return lbl

    def _btn(self, grid, r, c, text, slot, primary=False, danger=False):
        b = QPushButton(text)
        if primary:
            b.setObjectName("Primary")
        elif danger:
            b.setObjectName("Danger")
        b.clicked.connect(slot)
        grid.addWidget(b, r, c)
        return b

    def log(self, msg: str):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.console.appendPlainText(f"[{ts}] {msg}")

    def _run_async(self, fn, *args, on_done=None, busy_msg="Working..."):
        self.statusBar().showMessage(busy_msg)
        worker = Worker(fn, *args)

        def _ok(result):
            self.statusBar().showMessage("Ready")
            if on_done:
                on_done(result)
            self._workers.remove(worker)

        def _fail(err):
            self.statusBar().showMessage("Error")
            self.log(f"ERROR: {err}")
            self._workers.remove(worker)

        worker.finished_ok.connect(_ok)
        worker.failed.connect(_fail)
        self._workers.append(worker)
        worker.start()

    def _need_serial(self) -> str | None:
        if not self._current_serial:
            self.log("No target device selected. Click 'Scan ADB' first.")
            QMessageBox.warning(self, "No device", "Connect a device and Scan ADB first.")
            return None
        return self._current_serial

    def _confirm(self, title, text) -> bool:
        return QMessageBox.question(
            self, title, text, QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        ) == QMessageBox.Yes

    def _check_tools(self):
        a = "adb ✓" if adb.available() else "adb ✗"
        f = "fastboot ✓" if fastboot.available() else "fastboot ✗"
        p = "pyserial ✓" if ports.pyserial_available() else "pyserial ✗"
        self.tools_status.setText(f"{a}   |   {f}   |   {p}")
        if not adb.available():
            self.log("adb not found — put platform-tools next to the app or add to PATH.")

    # ------------------------------------------------------------ scan actions
    def scan_adb(self):
        self.log("Scanning ADB devices (resetting adb server)...")
        self._run_async(adb.scan, on_done=self._populate_devices,
                        busy_msg="Scanning ADB...")

    def _populate_devices(self, result):
        # result is a dict from adb.scan(): {devices, raw, ok}
        devices = result["devices"] if isinstance(result, dict) else result
        raw = result.get("raw", "") if isinstance(result, dict) else ""
        if isinstance(result, dict) and result.get("adb_version"):
            self.log(f"Using {result['adb_version']}")
        self.device_combo.blockSignals(True)
        self.device_combo.clear()
        if not devices:
            self.device_combo.blockSignals(False)
            self.device_state.setText("No device")
            self.device_state.setObjectName("StatusBad")
            self.device_state.setStyleSheet("color:#e5484d;font-weight:700;")
            self._current_serial = None
            self.log("No ADB devices found.")
            if raw:
                self.log("adb output:\n" + raw)
            self._log_no_device_help()
            # The phone may be in a non-ADB mode (Fastboot / diagnostic COM /
            # EDL). Auto-scan those so it is detected whatever mode it is in.
            self.log("Auto-checking Fastboot and serial ports ...")
            self.scan_fastboot()
            self.scan_ports()
            return
        for d in devices:
            label = f"{d.serial}  [{d.state}]"
            if d.model:
                label += f"  {d.model}"
            self.device_combo.addItem(label, d.serial)
        self.device_combo.blockSignals(False)
        self._on_device_changed(0)
        self.log(f"Found {len(devices)} device(s).")
        # Warn about states that block operations.
        for d in devices:
            if d.state == "unauthorized":
                self.log(f"⚠ {d.serial} is UNAUTHORIZED — on the phone tap "
                         "'Allow USB debugging' (tick 'Always allow'), then Scan again.")
            elif d.state == "offline":
                self.log(f"⚠ {d.serial} is OFFLINE — unplug/replug the cable or "
                         "toggle USB debugging, then Scan again.")

    def _log_no_device_help(self):
        self.log(
            "No phone detected. Checklist:\n"
            "  1) Enable Developer Options: Settings > About > tap 'Build number' 7x.\n"
            "  2) Turn ON 'USB debugging' in Developer Options.\n"
            "  3) Set USB mode to 'File Transfer / MTP' (not 'Charging only').\n"
            "  4) Tap 'Allow' on the 'Allow USB debugging?' prompt on the phone.\n"
            "  5) Install the OEM/Google USB driver on Windows (most common cause).\n"
            "  6) Try a genuine data cable and a different USB port.\n"
            "  7) Close other phone tools (DFT Pro, MiFlash, etc.) — they run their\n"
            "     own adb server on port 5037 and can hide the phone from this tool.\n"
            "Then click 'Scan ADB' again. For bootloader/EDL states use 'Scan Fastboot' / 'Scan PORT'."
        )

    def _on_device_changed(self, _idx):
        serial = self.device_combo.currentData()
        self._current_serial = serial
        if serial:
            self.device_state.setText(f"Connected: {serial}")
            self.device_state.setStyleSheet("color:#2fb37a;font-weight:700;")

    def scan_fastboot(self):
        self.log("Scanning Fastboot devices...")
        self._run_async(fastboot.list_devices, on_done=self._show_fastboot,
                        busy_msg="Scanning Fastboot...")

    def _show_fastboot(self, devices):
        self.fb_combo.blockSignals(True)
        self.fb_combo.clear()
        if not devices:
            self.fb_combo.blockSignals(False)
            self._current_fb_serial = None
            self.fb_state.setText("No fastboot device")
            self.fb_state.setStyleSheet("color:#e5484d;font-weight:700;")
            self.log("No fastboot devices found.")
            return
        for d in devices:
            self.fb_combo.addItem(f"{d.serial}  [{d.state}]", d.serial)
            self.log(f"Fastboot: {d.serial} [{d.state}]")
        self.fb_combo.blockSignals(False)
        self._on_fb_changed(0)

    def _on_fb_changed(self, _idx):
        serial = self.fb_combo.currentData()
        self._current_fb_serial = serial
        if serial:
            self.fb_state.setText(f"Fastboot target: {serial}")
            self.fb_state.setStyleSheet("color:#2fb37a;font-weight:700;")

    def _fb_serial(self) -> str | None:
        """Selected fastboot serial, or None to let the CLI pick a lone device."""
        return self._current_fb_serial

    def scan_ports(self):
        if not ports.pyserial_available():
            self.log("pyserial not installed — run: pip install pyserial")
            return
        self.log("Scanning serial ports...")
        self._run_async(ports.list_ports, on_done=self._show_ports,
                        busy_msg="Scanning ports...")

    def _show_ports(self, plist):
        if not plist:
            self.log("No serial ports detected.")
            return
        for p in plist:
            tag = " [EDL 9008]" if p.is_edl else (" [DIAG]" if p.is_diag else "")
            self.log(f"Port {p.device}: {p.description}{tag}")

    def stop_servers(self):
        # Actually terminate any in-flight tool process (flash/boot/sideload),
        # not just the adb server, so STOP means STOP.
        killed = runner.cancel_all()
        if killed:
            self.log(f"STOP: terminated {killed} running operation(s).")
        else:
            self.log("STOP: no operation was running.")
        self._run_async(adb.kill_server,
                        on_done=lambda r: self.log("adb server stopped."),
                        busy_msg="Stopping adb server...")

    # --------------------------------------------------------- device actions
    def read_info_adb(self):
        serial = self._need_serial()
        if not serial:
            return
        self.log(f"Reading info from {serial} ...")
        self._run_async(adb.read_info, serial, on_done=self._show_info,
                        busy_msg="Reading device info...")

    def _show_info(self, info: dict):
        self.log("──────── DEVICE INFO ────────")
        for k, v in info.items():
            self.log(f"  {k:<18}: {v}")
        self.log("─────────────────────────────")

    def read_fastboot_vars(self):
        self.log("Reading fastboot variables...")
        self._run_async(fastboot.getvar_all, self._fb_serial(),
                        on_done=lambda r: self.log(r.text),
                        busy_msg="Reading fastboot vars...")

    def logcat_dump(self):
        serial = self._need_serial()
        if not serial:
            return
        self._run_async(adb.logcat_dump, serial, on_done=lambda r: self.log(r.text),
                        busy_msg="Dumping logcat...")

    def take_screenshot(self):
        serial = self._need_serial()
        if not serial:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save screenshot",
                                              "screenshot.png", "PNG (*.png)")
        if not path:
            return
        self._run_async(adb.screenshot, serial, path,
                        on_done=lambda r: self.log(
                            f"Screenshot saved: {path}" if r.ok else r.text),
                        busy_msg="Capturing screen...")

    def run_shell(self):
        serial = self._need_serial()
        if not serial:
            return
        cmd, ok = QInputDialog.getText(self, "Shell command", "adb shell:")
        if not ok or not cmd.strip():
            return
        self.log(f"$ adb shell {cmd}")
        self._run_async(adb.shell, serial, cmd, on_done=lambda r: self.log(r.text),
                        busy_msg="Running shell...")

    def reboot_to(self, mode: str):
        serial = self._need_serial()
        if not serial:
            return
        target = mode or "system"
        self.log(f"Rebooting to {target} ...")
        self._run_async(adb.reboot, serial, mode,
                        on_done=lambda r: self.log(r.text or f"Reboot {target} sent."),
                        busy_msg=f"Rebooting to {target}...")

    # ------------------------------------------------------------ flashing
    def flash_partition(self):
        part, ok = QInputDialog.getText(self, "Flash partition",
                                        "Partition name (e.g. boot, recovery, system):")
        if not ok or not part.strip():
            return
        img, _ = QFileDialog.getOpenFileName(self, "Select image", "",
                                             "Images (*.img *.bin);;All (*)")
        if not img:
            return
        if not self._confirm("Confirm flash",
                             f"Flash '{img}' to partition '{part}'?\nThis can brick the device."):
            return
        self.log(f"fastboot flash {part} {os.path.basename(img)} "
                 f"(target: {self._fb_serial() or 'auto'}) ...")
        self._run_async(fastboot.flash, part.strip(), img, self._fb_serial(),
                        on_done=lambda r: self.log(r.text),
                        busy_msg="Flashing...")

    def boot_image(self):
        img, _ = QFileDialog.getOpenFileName(self, "Select boot image", "",
                                             "Images (*.img);;All (*)")
        if not img:
            return
        self._run_async(fastboot.boot_image, img, self._fb_serial(),
                        on_done=lambda r: self.log(r.text), busy_msg="Booting image...")

    def erase_partition(self):
        part, ok = QInputDialog.getText(self, "Erase partition", "Partition name:")
        if not ok or not part.strip():
            return
        if not self._confirm("Confirm erase", f"Erase partition '{part}'? This is destructive."):
            return
        self._run_async(fastboot.erase, part.strip(), self._fb_serial(),
                        on_done=lambda r: self.log(r.text), busy_msg="Erasing...")

    def set_active_slot(self):
        slot, ok = QInputDialog.getItem(self, "Set active slot", "Slot:", ["a", "b"], 0, False)
        if not ok:
            return
        self._run_async(fastboot.set_active, slot, self._fb_serial(),
                        on_done=lambda r: self.log(r.text), busy_msg="Setting slot...")

    def sideload_zip(self):
        serial = self._need_serial()
        if not serial:
            return
        zp, _ = QFileDialog.getOpenFileName(self, "Select OTA/ROM zip", "", "Zip (*.zip)")
        if not zp:
            return
        self.log("Device must be in Recovery > Apply update via ADB (sideload mode).")
        self._run_async(adb.sideload, serial, zp,
                        on_done=lambda r: self.log(r.text), busy_msg="Sideloading...")

    def install_apk(self):
        serial = self._need_serial()
        if not serial:
            return
        apk, _ = QFileDialog.getOpenFileName(self, "Select APK", "", "APK (*.apk)")
        if not apk:
            return
        self._run_async(adb.install_apk, serial, apk,
                        on_done=lambda r: self.log(r.text), busy_msg="Installing APK...")

    # -------------------------------------------------------- bootloader/reset
    def unlock_bl(self):
        if not self._confirm(
            "Unlock bootloader",
            "OEM unlock ERASES ALL DATA and must be confirmed on the device.\n"
            "Enable 'OEM unlocking' in Developer Options first. Continue?"):
            return
        self._run_async(fastboot.unlock_bootloader, self._fb_serial(),
                        on_done=lambda r: self.log(r.text), busy_msg="Unlocking bootloader...")

    def lock_bl(self):
        if not self._confirm("Lock bootloader",
                             "Re-lock bootloader? Only do this with stock firmware flashed."):
            return
        self._run_async(fastboot.lock_bootloader, self._fb_serial(),
                        on_done=lambda r: self.log(r.text), busy_msg="Locking bootloader...")

    def factory_reset(self):
        serial = self._need_serial()
        if not serial:
            return
        if not self._confirm(
            "Factory reset",
            "This boots the device to Recovery so you can perform the OFFICIAL "
            "factory reset (wipe data). Continue?"):
            return
        self.log("Booting to recovery for official factory reset...")
        self._run_async(adb.factory_reset_recovery, serial,
                        on_done=lambda r: self.log(r.text or "Sent to recovery."),
                        busy_msg="Rebooting to recovery...")

    def frp_info(self):
        QMessageBox.information(
            self, "FRP / Account lock",
            "ALYMAN Service Tool does not provide exploit-based FRP or account "
            "bypass, which are commonly used to unlock stolen devices.\n\n"
            "The legitimate path for a device you own/are authorized to service:\n"
            "  1. Perform an official Factory Reset.\n"
            "  2. Sign in with the Google/Manufacturer account previously used, or\n"
            "  3. Use the vendor's official account-recovery / de-registration service.\n\n"
            "IMEI modification is illegal and is not provided.")
        self.log("FRP/account: use official factory reset + owner credentials.")

    # ---------------------------------------------------------------- logging
    def save_log(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save log", "alyman_log.txt",
                                              "Text (*.txt)")
        if not path:
            return
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.console.toPlainText())
        self.log(f"Log saved: {path}")
