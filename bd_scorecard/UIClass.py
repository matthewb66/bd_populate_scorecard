from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QSplitter, QVBoxLayout, QWidget,
)


class ProjectVersionDialog(QDialog):
    """Modal dialog for selecting a Black Duck project and version."""

    def __init__(self, bd, initial_project: str = ''):
        super().__init__()
        self.bd = bd
        self.selected_project = ''
        self.selected_version = ''
        self._projects: list[tuple[str, dict]] = []

        self._setup_ui()
        self._load_projects(initial_project)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _setup_ui(self):
        self.setWindowTitle('Select Black Duck Project / Version')
        self.resize(700, 420)

        layout = QVBoxLayout(self)

        # Filter bar
        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel('Filter:'))
        self._search = QLineEdit()
        self._search.setPlaceholderText('Type to filter projects…')
        self._search.textChanged.connect(self._filter_projects)
        filter_row.addWidget(self._search)
        layout.addLayout(filter_row)

        # Projects | Versions side-by-side, each with a title label
        splitter = QSplitter(Qt.Orientation.Horizontal)

        self._project_list = QListWidget()
        proj_pane = QWidget()
        proj_layout = QVBoxLayout(proj_pane)
        proj_layout.setContentsMargins(0, 0, 0, 0)
        proj_layout.addWidget(QLabel('Project:'))
        proj_layout.addWidget(self._project_list)

        self._version_list = QListWidget()
        ver_pane = QWidget()
        ver_layout = QVBoxLayout(ver_pane)
        ver_layout.setContentsMargins(0, 0, 0, 0)
        ver_layout.addWidget(QLabel('Version:'))
        ver_layout.addWidget(self._version_list)

        splitter.addWidget(proj_pane)
        splitter.addWidget(ver_pane)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter)

        # OK / Cancel
        self._buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self._ok_btn = self._buttons.button(QDialogButtonBox.StandardButton.Ok)
        self._ok_btn.setEnabled(False)
        self._buttons.accepted.connect(self._on_accept)
        self._buttons.rejected.connect(self.reject)
        layout.addWidget(self._buttons)

        self._project_list.currentTextChanged.connect(self._on_project_selected)
        self._version_list.currentTextChanged.connect(self._on_version_selected)

    # ------------------------------------------------------------------
    # Data loading
    # ------------------------------------------------------------------

    def _load_projects(self, initial_project: str):
        try:
            projects = list(self.bd.get_resource('projects', params={'sort': 'name'}))
        except Exception:
            return
        self._projects = [(p['name'], p) for p in projects]
        self._populate_project_list(initial_project)

    def _populate_project_list(self, select_name: str = ''):
        filter_text = self._search.text().lower()
        self._project_list.clear()
        for name, _ in self._projects:
            if filter_text in name.lower():
                self._project_list.addItem(name)
        if select_name:
            hits = self._project_list.findItems(select_name, Qt.MatchFlag.MatchExactly)
            if hits:
                self._project_list.setCurrentItem(hits[0])

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _filter_projects(self):
        self._populate_project_list()

    def _on_project_selected(self, name: str):
        self._version_list.clear()
        self._ok_btn.setEnabled(False)
        if not name:
            return
        proj_dict = next((p for n, p in self._projects if n == name), None)
        if not proj_dict:
            return
        try:
            versions = list(
                self.bd.get_resource('versions', parent=proj_dict, params={'sort': 'versionName'})
            )
        except Exception:
            return
        for v in versions:
            self._version_list.addItem(v['versionName'])

    def _on_version_selected(self, version_name: str):
        self._ok_btn.setEnabled(bool(self._project_list.currentItem() and version_name))

    def _on_accept(self):
        proj_item = self._project_list.currentItem()
        ver_item = self._version_list.currentItem()
        if proj_item and ver_item:
            self.selected_project = proj_item.text()
            self.selected_version = ver_item.text()
            self.accept()
