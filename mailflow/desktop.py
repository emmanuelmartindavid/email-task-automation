"""Offline PyQt5 desktop preview. Never opens an email client."""
import sys
from pathlib import Path

from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import (
    QApplication, QComboBox, QDateEdit, QFormLayout, QGroupBox, QHBoxLayout,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
    QPushButton, QSplitter, QTextBrowser, QVBoxLayout, QWidget, QFileDialog,
)
from PyQt5.QtGui import QFont

from .planner import TASKS, load_branches
from .session import PreviewSession


class LocalPreview(QTextBrowser):
    def loadResource(self, resource_type, name):
        # No file or network subresources, even if a template refers to them.
        return None


class PreviewWindow(QMainWindow):
    def __init__(self, branches, database):
        super().__init__()
        self.session = PreviewSession(branches)
        self.database = Path(database)
        self.setWindowTitle("MailFlow | Offline draft studio")
        self.resize(1100, 720)
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        heading = QLabel("MailFlow")
        heading.setStyleSheet("font-size: 27px; font-weight: 700;")
        layout.addWidget(heading)
        layout.addWidget(QLabel("OFFLINE PREVIEW  ·  Synthetic recipients only  ·  No email delivery"))
        splitter = QSplitter(Qt.Horizontal)
        layout.addWidget(splitter, 1)
        controls = QWidget()
        form = QVBoxLayout(controls)
        fields = QFormLayout()
        self.task = QComboBox()
        self.task.addItems(sorted(TASKS))
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        self.date.setDisplayFormat("yyyy-MM-dd")
        self.patches = QLineEdit()
        self.patches.setPlaceholderText("KB1, KB2")
        fields.addRow("Workflow", self.task)
        fields.addRow("Migration date", self.date)
        fields.addRow("Patch IDs", self.patches)
        form.addLayout(fields)
        form.addWidget(QLabel("Select branches"))
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter by name or code")
        form.addWidget(self.search)
        self.branches = QListWidget()
        for code, name in sorted(branches.items()):
            item = QListWidgetItem(f"{code}  ·  {name}")
            item.setData(Qt.UserRole, code)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Unchecked)
            self.branches.addItem(item)
        form.addWidget(self.branches, 1)
        self.generate_button = QPushButton("Generate preview")
        form.addWidget(self.generate_button)
        self.record_button = QPushButton("Record reviewed drafts locally")
        self.record_button.setEnabled(False)
        form.addWidget(self.record_button)
        splitter.addWidget(controls)
        right = QWidget()
        preview_layout = QVBoxLayout(right)
        self.count = QLabel("No preview generated")
        preview_layout.addWidget(self.count)
        self.drafts = QListWidget()
        preview_layout.addWidget(self.drafts, 1)
        self.recipient = QLabel()
        self.recipient.setTextFormat(Qt.PlainText)
        self.recipient.setWordWrap(True)
        preview_layout.addWidget(self.recipient)
        self.subject = QLabel()
        self.subject.setTextFormat(Qt.PlainText)
        self.subject.setWordWrap(True)
        preview_layout.addWidget(self.subject)
        self.body = LocalPreview()
        self.body.setOpenLinks(False)
        self.body.setOpenExternalLinks(False)
        preview_layout.addWidget(self.body, 2)
        splitter.addWidget(right)
        splitter.setSizes([340, 740])
        self.statusBar().showMessage("Ready. No mailbox connected.")
        self.task.currentTextChanged.connect(self.task_changed)
        self.date.dateChanged.connect(self.invalidate)
        self.patches.textChanged.connect(self.invalidate)
        self.branches.itemChanged.connect(self.invalidate)
        self.search.textChanged.connect(self.filter_branches)
        self.generate_button.clicked.connect(self.generate)
        self.record_button.clicked.connect(self.record)
        self.drafts.currentRowChanged.connect(self.show_draft)
        self.task_changed(self.task.currentText())

    def task_changed(self, task):
        self.patches.setEnabled(task == "Dia-Migracion")
        if task != "Dia-Migracion":
            self.patches.clear()
        self.invalidate()

    def filter_branches(self, query):
        for index in range(self.branches.count()):
            item = self.branches.item(index)
            item.setHidden(query.casefold() not in item.text().casefold())

    def invalidate(self, *_):
        self.session.invalidate()
        self.drafts.clear()
        self.count.setText("Generate a preview to review drafts")
        self.recipient.clear()
        self.subject.clear()
        self.body.clear()
        self.record_button.setEnabled(False)

    def generate(self):
        self.invalidate()
        codes = [self.branches.item(i).data(Qt.UserRole)
                 for i in range(self.branches.count())
                 if self.branches.item(i).checkState() == Qt.Checked]
        patches = [part.strip() for part in self.patches.text().split(",") if part.strip()]
        try:
            result = self.session.generate(codes, self.task.currentText(), self.date.date().toString("yyyy-MM-dd"), patches)
        except (ValueError, OSError, TypeError) as exc:
            self.statusBar().showMessage(str(exc))
            return
        for draft in result["drafts"]:
            self.drafts.addItem(draft["subject"])
        self.count.setText(f'{len(result["drafts"])} draft(s) ready for review')
        self.record_button.setEnabled(True)
        self.drafts.setCurrentRow(0)
        self.statusBar().showMessage("Preview generated; nothing recorded or sent.")

    def show_draft(self, index):
        preview = self.session.preview
        if preview is None or not 0 <= index < len(preview["drafts"]):
            return
        draft = preview["drafts"][index]
        self.recipient.setText("To: " + ", ".join(draft["recipients"]))
        self.subject.setText("Subject: " + draft["subject"])
        self.body.setHtml(draft["html_body"])

    def record(self):
        result = self.session.preview
        if result is None:
            return
        if QMessageBox.question(self, "Record local preview", f'Record {len(result["drafts"])} synthetic draft(s) in the local ledger?',
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        try:
            outcome = self.session.record(self.database)
        except Exception as exc:
            QMessageBox.warning(self, "Local ledger error", str(exc))
            return
        self.statusBar().showMessage("Created: {created} · unchanged: {unchanged} · conflicts: {conflicts}".format(**outcome))


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    root = Path(__file__).resolve().parent.parent
    window = PreviewWindow(load_branches(root / "sucursales.csv"),
                           Path.home() / ".mailflow" / "history.db")
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
