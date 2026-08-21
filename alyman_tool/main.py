#!/usr/bin/env python3
"""
ALYMAN Service Tool — entry point.

A real desktop servicing tool for Android devices, built on the official
adb / fastboot binaries. Modern DFT-style tabbed interface.

Run:  python main.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    try:
        from PyQt5.QtWidgets import QApplication
    except ImportError:
        print("PyQt5 is required. Install it with:  pip install -r requirements.txt")
        return 1

    from ui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName("ALYMAN Service Tool")
    win = MainWindow()
    win.show()
    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
