"""Background worker so real device commands never freeze the UI."""
from __future__ import annotations

from PyQt5.QtCore import QThread, pyqtSignal


class Worker(QThread):
    finished_ok = pyqtSignal(object)
    log = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self._fn = fn
        self._args = args
        self._kwargs = kwargs

    def run(self):
        try:
            result = self._fn(*self._args, **self._kwargs)
            self.finished_ok.emit(result)
        except Exception as exc:  # pragma: no cover - defensive
            self.failed.emit(str(exc))
