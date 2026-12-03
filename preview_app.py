"""PyInstaller entry point for the offline studio."""
import sys
import tempfile
from pathlib import Path

from mailflow.desktop import main, PreviewWindow
from mailflow.planner import load_branches


def smoke():
    from PyQt5.QtCore import Qt
    from PyQt5.QtWidgets import QApplication
    app = QApplication([])
    root = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as directory:
        database = Path(directory) / "history.db"
        window = PreviewWindow(load_branches(root / "sucursales.csv"), database)
        window.task.setCurrentText("tarea-conforme")
        window.branches.item(0).setCheckState(Qt.Checked)
        window.generate_button.click()
        if window.drafts.count() != 1 or database.exists():
            raise RuntimeError("Packaged preview failed")
        if "example.invalid" not in window.recipient.text():
            raise RuntimeError("Unexpected preview recipient")
        window.close()
    return 0


if __name__ == "__main__":
    sys.exit(smoke() if sys.argv[1:] == ["--self-test"] else main())
