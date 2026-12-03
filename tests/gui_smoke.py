import os
import tempfile
from pathlib import Path
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QMessageBox
from mailflow.desktop import PreviewWindow

app = QApplication([])
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    window = PreviewWindow({"0001":"Demo One","0002":"Demo Two"}, path / "ledger.db")
    window.task.setCurrentText("tarea-conforme")
    window.branches.item(0).setCheckState(Qt.Checked)
    window.branches.item(1).setCheckState(Qt.Checked)
    window.generate_button.click()
    assert window.drafts.count() == 2
    assert window.record_button.isEnabled()
    assert "example.invalid" in window.recipient.text()
    assert not (path / "ledger.db").exists()
    original = QMessageBox.question
    QMessageBox.question = lambda *args, **kwargs: QMessageBox.Yes
    try:
        window.record_button.click()
        assert (path / "ledger.db").exists()
        window.record_button.click()
        assert "unchanged: 2" in window.statusBar().currentMessage()
    finally:
        QMessageBox.question = original
    window.show()
    app.processEvents()
    artifact = Path("artifacts")
    artifact.mkdir(exist_ok=True)
    assert window.grab().save(str(artifact / "mailflow-preview.png"))
    window.branches.item(0).setCheckState(Qt.Unchecked)
    assert not window.record_button.isEnabled()
    window.close()
print("GUI preview, explicit record, replay and invalidation verified.")
