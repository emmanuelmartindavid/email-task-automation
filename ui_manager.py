import os
import json
import logging
from datetime import datetime
from typing import List, Tuple, Optional
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFileDialog, QCompleter,
    QComboBox, QProgressBar, QListWidget, QListWidgetItem
)
from PyQt5.QtCore import Qt, QStringListModel
from PyQt5.QtGui import QIcon
import csv

logger = logging.getLogger(__name__)

class EmailGeneratorUI(QWidget):
    def __init__(self, email_manager, config_path: str = "config.json"):
        """Initialize the UI with email manager and configuration."""
        super().__init__()
        self.email_manager = email_manager
        self.config = self._load_config(config_path)
        self.branches = []
        self.init_ui()
        
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            raise
            
    def _get_all_task_types(self) -> List[str]:
        """Get all available task types from config."""
        tasks = (
            self.config["tasks"]["grouped_tasks"] +
            self.config["tasks"]["individual_tasks"] +
            ["Dia-Migracion"]  # Add migration day as special option
        )
        return sorted(tasks)
        
    def init_ui(self):
        """Initialize the user interface."""
        self.resize(
            self.config["ui"]["window_size"]["width"],
            self.config["ui"]["window_size"]["height"]
        )
        self.setWindowIcon(QIcon("correo.ico"))
        self.setWindowTitle("Generador de Correos de Migración")
        
        # Create main layout
        layout = QVBoxLayout()
        
        # Add progress bar
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        
        # Add email account selection
        layout.addWidget(QLabel("Seleccionar Cuenta:"))
        self.email_account = QComboBox()
        self._load_email_accounts()
        layout.addWidget(self.email_account)
        
        # Add task selection
        layout.addWidget(QLabel("Seleccionar Tarea:"))
        self.task_type = QComboBox()
        self.task_type.addItems(self._get_all_task_types())
        layout.addWidget(self.task_type)
        
        # Add week number input
        week_layout = QHBoxLayout()
        layout.addWidget(QLabel("Número de Semana:"))
        self.week_number = QLineEdit()
        self.week_number.setPlaceholderText("Ej: 23")
        self.create_week_folder_btn = QPushButton("Crear Carpetas de Semana")
        self.create_week_folder_btn.clicked.connect(self._create_week_folders)
        week_layout.addWidget(self.week_number)
        week_layout.addWidget(self.create_week_folder_btn)
        layout.addLayout(week_layout)
        
        # Add branch search and selection
        search_layout = QHBoxLayout()
        self.branch_search = QComboBox()
        self.branch_search.setEditable(True)
        self.branch_search.setInsertPolicy(QComboBox.NoInsert)
        self.branch_search.setPlaceholderText("Buscar sucursal...")
        search_layout.addWidget(self.branch_search)
        
        self.branch_list = QListWidget()
        self.branch_list.setSelectionMode(QListWidget.MultiSelection)
        self._load_branches()
        
        layout.addLayout(search_layout)
        layout.addWidget(QLabel("Sucursales Seleccionadas:"))
        layout.addWidget(self.branch_list)
        
        # Add branch code display
        layout.addWidget(QLabel("Códigos de Sucursal:"))
        self.branch_codes = QLineEdit()
        self.branch_codes.setReadOnly(True)
        layout.addWidget(self.branch_codes)
        
        # Add patches input for migration day
        self.patches_label = QLabel("Parches (separados por coma):")
        layout.addWidget(self.patches_label)
        self.patches = QLineEdit()
        layout.addWidget(self.patches)
        
        # Add date input
        layout.addWidget(QLabel("Fecha (DD/MM/AAAA):"))
        self.date_input = QLineEdit()
        self.date_input.setInputMask("99/99/9999")
        layout.addWidget(self.date_input)
        
        # Add template folder selection
        folder_layout = QHBoxLayout()
        layout.addWidget(QLabel("Carpeta de Plantillas:"))
        self.template_folder = QLineEdit()
        self.select_folder_btn = QPushButton("Seleccionar")
        self.select_folder_btn.clicked.connect(self._select_template_folder)
        folder_layout.addWidget(self.template_folder)
        folder_layout.addWidget(self.select_folder_btn)
        layout.addLayout(folder_layout)
        
        # Add generate button
        self.generate_btn = QPushButton("Generar Correo")
        self.generate_btn.clicked.connect(self._generate_email)
        layout.addWidget(self.generate_btn)
        
        self.setLayout(layout)
        
        # Connect signals
        self.branch_search.editTextChanged.connect(self._filter_branches)
        self.branch_list.itemSelectionChanged.connect(self._update_branch_codes)
        self.task_type.currentTextChanged.connect(self._update_ui_for_task)
        
        # Initial UI update
        self._update_ui_for_task(self.task_type.currentText())
        
        # Load last settings
        self._load_last_settings()
        
    def _load_email_accounts(self):
        """Load available email accounts into combo box."""
        try:
            accounts = self.email_manager.get_email_accounts()
            for name, account in accounts:
                self.email_account.addItem(name, account)
        except Exception as e:
            logger.error(f"Error loading email accounts: {e}")
            QMessageBox.critical(self, "Error", 
                               "No se pudieron cargar las cuentas de correo")
            
    def _load_branches(self):
        """Load branches from CSV file."""
        try:
            with open(self.config["paths"]["sucursales_csv"], 
                     newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    name = row["Sucursal"].strip()
                    code = row["Codigo"].strip()
                    display_name = f"{name} ({code})"
                    self.branches.append((name, code))
                    self.branch_list.addItem(display_name)
                    self.branch_search.addItem(display_name)
        except Exception as e:
            logger.error(f"Error loading branches: {e}")
            QMessageBox.critical(self, "Error", 
                               "No se pudieron cargar las sucursales")
            
    def _filter_branches(self, text: str):
        """Filter branch list based on search text."""
        for i in range(self.branch_list.count()):
            item = self.branch_list.item(i)
            item.setHidden(
                text.lower() not in item.text().lower()
            )
            
    def _update_branch_codes(self):
        """Update branch codes display based on selection."""
        codes = []
        for item in self.branch_list.selectedItems():
            # Extract code between parentheses
            display_name = item.text()
            code = display_name[display_name.rfind("(") + 1:display_name.rfind(")")]
            codes.append(code)
        self.branch_codes.setText(", ".join(codes))

    def _get_selected_branch_info(self) -> List[Tuple[str, str]]:
        """Get name and code for selected branches."""
        branch_info = []
        for item in self.branch_list.selectedItems():
            display_name = item.text()
            # Name is everything before parentheses
            name = display_name[:display_name.rfind("(")].strip()
            # Code is between parentheses
            code = display_name[display_name.rfind("(") + 1:display_name.rfind(")")]
            branch_info.append((name, code))
        return branch_info

    def _update_ui_for_task(self, task_type: str):
        """Update UI elements based on selected task type."""
        is_migration_day = task_type == "Dia-Migracion"
        self.patches_label.setVisible(is_migration_day)
        self.patches.setVisible(is_migration_day)
        self.patches.setEnabled(is_migration_day)
        
        # Update branch selection mode
        if task_type in self.config["tasks"]["individual_tasks"]:
            # For individual tasks, allow multiple selection
            self.branch_list.setSelectionMode(QListWidget.MultiSelection)
        elif task_type in self.config["tasks"]["grouped_tasks"]:
            # For grouped tasks, allow multiple selection
            self.branch_list.setSelectionMode(QListWidget.MultiSelection)
        else:  # Migration day
            # For migration day, allow multiple selection
            self.branch_list.setSelectionMode(QListWidget.MultiSelection)
        
    def _select_template_folder(self):
        """Open folder selection dialog."""
        folder = QFileDialog.getExistingDirectory(
            self, "Seleccionar Carpeta de Plantillas"
        )
        if folder:
            self.template_folder.setText(folder)
            
    def _validate_inputs(self) -> Tuple[bool, str]:
        """Validate all input fields."""
        if not self.branch_list.selectedItems():
            return False, "Selecciona al menos una sucursal"
            
        if not self._validate_date(self.date_input.text()):
            return False, "La fecha ingresada no es válida"
            
        if not self.template_folder.text():
            return False, "Selecciona una carpeta de plantillas"
            
        if not os.path.exists(self.template_folder.text()):
            return False, "La carpeta de plantillas seleccionada no existe"
            
        return True, ""
        
    def _validate_date(self, date: str) -> bool:
        """Validate date format."""
        try:
            datetime.strptime(date, "%d/%m/%Y")
            return True
        except ValueError:
            return False
            
    def _generate_email(self):
        """Generate email based on current inputs."""
        try:
            # Validate inputs
            is_valid, error_message = self._validate_inputs()
            if not is_valid:
                QMessageBox.warning(self, "Error de validación", error_message)
                return
                
            # Show progress bar
            self.progress.setVisible(True)
            self.progress.setValue(0)
            
            # Get selected branches using the new helper method
            branch_info = self._get_selected_branch_info()
                
            # Get other inputs
            account = self.email_account.currentData()
            task_type = self.task_type.currentText()
            template_folder = self.template_folder.text()
            date = self.date_input.text()
            parches = (self.patches.text().split(",") 
                      if self.patches.text().strip() else None)
            
            # Generate email based on task type
            if task_type in self.config["tasks"]["grouped_tasks"]:
                # Para tareas agrupadas, enviar todas las sucursales juntas
                self.progress.setValue(50)
                self.email_manager.generate_email(
                    account=account,
                    task_type=task_type,
                    branch_info=branch_info,
                    template_folder=template_folder,
                    migration_date=date
                )
                self.progress.setValue(100)
            elif task_type in self.config["tasks"]["individual_tasks"]:
                # Para tareas individuales, enviar un correo por sucursal
                total_branches = len(branch_info)
                for i, branch in enumerate(branch_info):
                    self.progress.setValue(int((i / total_branches) * 100))
                    self.email_manager.generate_email(
                        account=account,
                        task_type=task_type,
                        branch_info=[branch],
                        template_folder=template_folder,
                        migration_date=date
                    )
                self.progress.setValue(100)
            else:  # Migration day
                # For migration day, send all necessary emails
                self.progress.setValue(25)
                self.email_manager.generate_email(
                    account=account,
                    task_type=task_type,
                    branch_info=branch_info,
                    template_folder=template_folder,
                    migration_date=date,
                    parches=parches
                )
                self.progress.setValue(100)
                
            self._save_settings()
            QMessageBox.information(
                self, "Éxito", 
                "Los correos se han generado correctamente"
            )
            
        except Exception as e:
            logger.error(f"Error generating email: {e}", exc_info=True)
            QMessageBox.critical(
                self, "Error",
                f"Error al generar los correos: {str(e)}"
            )
        finally:
            self.progress.setVisible(False)
            
    def _load_last_settings(self):
        """Load last used settings."""
        try:
            if os.path.exists('last_settings.json'):
                with open('last_settings.json', 'r') as f:
                    settings = json.load(f)
                    
                if 'template_folder' in settings:
                    self.template_folder.setText(settings['template_folder'])
                if 'task_type' in settings:
                    index = self.task_type.findText(settings['task_type'])
                    if index >= 0:
                        self.task_type.setCurrentIndex(index)
                if 'date' in settings:
                    self.date_input.setText(settings['date'])
                    
        except Exception as e:
            logger.warning(f"Could not load last settings: {e}")
            
    def _save_settings(self):
        """Save current settings."""
        try:
            settings = {
                'template_folder': self.template_folder.text(),
                'task_type': self.task_type.currentText(),
                'date': self.date_input.text()
            }
            with open('last_settings.json', 'w') as f:
                json.dump(settings, f)
        except Exception as e:
            logger.warning(f"Could not save settings: {e}")

    def _create_week_folders(self):
        """Create folders in Outlook for the specified week and selected branches."""
        try:
            # Validate week number
            week_num = self.week_number.text().strip()
            if not week_num.isdigit():
                QMessageBox.warning(self, "Error", "Please enter a valid week number")
                return

            # Get selected branches
            selected_branches = self._get_selected_branch_info()
            if not selected_branches:
                QMessageBox.warning(self, "Error", "Please select at least one branch")
                return

            # Get selected Outlook account
            account = self.email_account.currentData()
            if not account:
                QMessageBox.warning(self, "Error", "Please select an email account")
                return

            # Get Drafts folder
            drafts_folder = account.Folders["Borradores"]
            
            # Crear carpeta de la semana
            week_folder_name = f"Semana_{week_num}"
            try:
                week_folder = drafts_folder.Folders[week_folder_name]
            except:
                week_folder = drafts_folder.Folders.Add(week_folder_name)

            # Crear subcarpetas para cada sucursal
            for name, code in selected_branches:
                folder_name = f"{name} ({code})"
                try:
                    week_folder.Folders[folder_name]
                except:
                    week_folder.Folders.Add(folder_name)

            QMessageBox.information(
                self,
                "Éxito",
                f"Se han creado las carpetas para la Semana {week_num} en Outlook correctamente"
            )

        except Exception as e:
            logger.error(f"Error creating Outlook folders: {e}", exc_info=True)
            QMessageBox.critical(
                self,
                "Error",
                f"Error al crear las carpetas en Outlook: {str(e)}"
            ) 