import os
import logging
import win32com.client
from typing import List, Tuple, Optional
import json

logger = logging.getLogger(__name__)

class EmailManager:
    GROUPED_TASKS = ["tarea-notificacion", "tarea-9", "tarea-2", "tarea-4"]
     INDIVIDUAL_TASKS = ["tarea-conforme"]
    # Emails for migration day
    MIGRATION_DAY_TASKS = ["13", "14", "15", "17", "18", "19", "26", "27", "28"]

    def __init__(self, config_path: str = "config.json"):
        """Initialize the email manager with configuration."""
        self.config = self._load_config(config_path)
        self.outlook = win32com.client.Dispatch("Outlook.Application")
        self.mapi = self.outlook.GetNamespace("MAPI")
        
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            raise
            
    def get_email_accounts(self) -> List[Tuple[str, object]]:
        """Get available email accounts."""
        accounts = []
        for folder in self.mapi.Folders:
            accounts.append((folder.Name, folder))
        return accounts
        
    def generate_email(self, 
                      account: object,
                      task_type: str,
                      branch_info: List[Tuple[str, str]],
                      template_folder: str,
                      migration_date: str,
                      parches: Optional[List[str]] = None) -> None:
        """
        Generate email based on task type and branch information.
        """
        try:
            if task_type == "Dia-Migracion":
                self._generate_migration_day_emails(
                    account, branch_info, template_folder, 
                    migration_date, parches
                )
            elif task_type in self.GROUPED_TASKS:
                self._generate_grouped_email(
                    account, task_type, branch_info,
                    template_folder, migration_date
                )
            elif task_type in self.INDIVIDUAL_TASKS:
                self._generate_individual_emails(
                    account, task_type, branch_info,
                    template_folder, migration_date
                )
            else:
                self._generate_regular_email(
                    account, task_type, branch_info,
                    template_folder, migration_date
                )
                
        except Exception as e:
            logger.error(f"Error generating email: {e}", exc_info=True)
            raise

    def _generate_migration_day_emails(self, account, branch_info: List[Tuple[str, str]],
                                     template_folder: str, date: str, parches: Optional[List[str]] = None):
        """Generate all emails for migration day for each branch."""
        for branch_name, branch_code in branch_info:
            # Create folder for the branch
            target_folder = self._get_or_create_folder(account, branch_name, branch_code)
            
            # Generate each email in migration sequence
            for task_num in self.MIGRATION_DAY_TASKS:
                # Clean and process patches
                if parches:
                    parches = [p.strip() for p in parches if p.strip()]
                
                # Try both filename formats
                template_paths = [
                    os.path.join(template_folder, f"tarea-{task_num}.oft"),
                    os.path.join(template_folder, f"{task_num}.oft")
                ]
                
                template_path = None
                for path in template_paths:
                    if os.path.exists(path):
                        template_path = path
                        break
                
                if template_path:
                    # If task 18 and patches exist, create multiple emails
                    if task_num == "18" and parches:
                        logger.info(f"Generating patch emails for branch {branch_name}")
                        for parche in parches:
                            self._create_migration_email(
                                template_path, target_folder,
                                branch_name, branch_code, date,
                                parche=parche
                            )
                    else:
                        self._create_migration_email(
                            template_path, target_folder,
                            branch_name, branch_code, date
                        )
                else:
                    logger.warning(f"Template not found for task {task_num}")

    def _generate_grouped_email(self, account, task_type: str,
                              branch_info: List[Tuple[str, str]],
                              template_folder: str, date: str):
        """Generate a single email for multiple branches."""
        template_path = os.path.join(template_folder, f"{task_type}.oft")
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template not found: {template_path}")
            
        mail = self.outlook.CreateItemFromTemplate(template_path)
        
        # Apply specific variables based on task type
        if task_type == "tarea-notificacion":
            self._apply_notification_template(mail, branch_info, date)
            self._set_email_recipients(mail, branch_info)  # Only for notification
        else:
            self._apply_multi_branch_template(mail, branch_info, date)
            
        target_folder = account.Folders["Borradores"]
        self._save_email(mail, target_folder)

    def _generate_individual_emails(self, account, task_type: str,
                                 branch_info: List[Tuple[str, str]],
                                 template_folder: str, date: str):
        """Generate separate emails for each branch."""
        template_path = os.path.join(template_folder, f"{task_type}.oft")
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template not found: {template_path}")
            
        for branch_name, branch_code in branch_info:
            mail = self.outlook.CreateItemFromTemplate(template_path)
            self._apply_single_branch_template(mail, (branch_name, branch_code), date)
            
            # Only apply suffixes for tarea-conforme
            if task_type == "tarea-conforme":
                self._set_email_recipients(mail, [(branch_name, branch_code)])
                
            target_folder = account.Folders["Borradores"]
            self._save_email(mail, target_folder)

    def _create_migration_email(self, template_path: str, target_folder: object,
                              branch_name: str, branch_code: str,
                              date: str, parche: Optional[str] = None):
        """Create a single migration email from template."""
        mail = self.outlook.CreateItemFromTemplate(template_path)
        
        variables = {
            "SUCURSAL": f"{branch_name}\u00A0({branch_code})",
            "CODIGO": branch_code,
            "FECHA": date
        }
        
        if parche:
            variables["PARCHE"] = parche
            
        self._apply_variables(mail, variables)
        # Don't modify recipients for migration emails
        self._save_email(mail, target_folder)

    def _generate_regular_email(self, account, task_type, branch_info,
                              template_folder, date):
        """Generate regular task email."""
        template_path = os.path.join(template_folder, f"{task_type}.oft")
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template not found: {template_path}")
            
        mail = self.outlook.CreateItemFromTemplate(template_path)
        self._apply_email_variables(mail, task_type, branch_info, date)
        
        # Only apply suffixes for notification and conforme
        if task_type in ["tarea-notificacion", "tarea-conforme"]:
            self._set_email_recipients(mail, branch_info)
            
        target_folder = account.Folders["Borradores"]
        self._save_email(mail, target_folder)
        
    def _get_valid_templates(self, folder: str) -> List[str]:
        """Get valid OFT templates from folder."""
        if not os.path.exists(folder):
            raise FileNotFoundError(f"Template folder not found: {folder}")
            
        return [f for f in os.listdir(folder)
                if f.endswith(".oft")
                and f.startswith("tarea-")]
                
    def _get_or_create_folder(self, account, branch_name: str, 
                             branch_code: str) -> object:
        """Get or create folder for branch emails."""
        drafts = account.Folders["Borradores"]
        folder_name = f"{branch_name.strip()} ({branch_code.strip()})"
        
        try:
            return drafts.Folders[folder_name]
        except:
            return drafts.Folders.Add(folder_name)
            
    def _create_email_from_template(self, template: str, target_folder: object,
                                  branch_name: str, branch_code: str,
                                  date: str, patches: Optional[List[str]]):
        """Create email from template and save to target folder."""
        mail = self.outlook.CreateItemFromTemplate(template)
        
        variables = {
            "SUCURSAL": f"{branch_name}\u00A0({branch_code})",
            "CODIGO": branch_code,
            "FECHA": date
        }
        
        if patches:
            for patch in patches:
                variables["PARCHE"] = patch
                self._apply_variables(mail, variables)
                self._save_email(mail, target_folder)
        else:
            self._apply_variables(mail, variables)
            self._save_email(mail, target_folder)
            
    def _apply_email_variables(self, mail, task_type: str,
                             branch_info: List[Tuple[str, str]], date: str):
        """Apply variables to email template based on task type."""
        if task_type == "tarea-notificacion":
            self._apply_notification_template(mail, branch_info, date)
        elif task_type in ["tarea-11", "tarea-conforme"]:
            self._apply_single_branch_template(mail, branch_info[0], date)
        else:
            self._apply_multi_branch_template(mail, branch_info, date)
            
    def _apply_notification_template(self, mail, branch_info: List[Tuple[str, str]],
                                   date: str):
        """Apply notification specific template variables."""
        table = self._generate_notification_table(branch_info, date)
        mail.HTMLBody = mail.HTMLBody.replace("{{TABLA}}", table)
        
        branches_text = ", ".join(f"{name} ({code})" for name, code in branch_info)
        mail.Subject = mail.Subject.replace("{{SUCURSAL}}", branches_text)
        mail.Subject = mail.Subject.replace("{{FECHA}}", date)
        
    def _generate_notification_table(self, branch_info: List[Tuple[str, str]],
                                   date: str) -> str:
        """Generate HTML table for notification email."""
        table = '''
        <table border="1" cellpadding="5" cellspacing="0" 
               style="border-collapse: collapse; width: 100%;">
            <thead style="background-color: #4F81BD; color: white;">
                <tr>
                    <th colspan="5" style="font-size: 18px; padding: 10px;">
                        DEPLOYMENT MIGRACION WINDOWS 2019 - SRV - SUCURSALES
                    </th>
                </tr>
                <tr>
                    <th>SUCURSAL</th>
                    <th>COD</th>
                    <th>NOMBRE</th>
                    <th>ZONAL</th>
                    <th>FECHA DE MIGRACION</th>
                </tr>
            </thead>
            <tbody>
        '''
        
        for name, code in branch_info:
            table += f'''
                <tr>
                    <td>{name}</td>
                    <td>{code}</td>
                    <td>{name}</td>
                    <td></td>
                    <td style="background-color: #F2A0AE">{date}</td>
                </tr>
            '''
            
        table += '</tbody></table>'
        return table
        
    def _apply_single_branch_template(self, mail, branch_info: Tuple[str, str],
                                    date: str):
        """Apply template variables for single branch tasks."""
        name, code = branch_info
        for var in ["SUCURSAL", "CODIGO"]:
            value = name if var == "SUCURSAL" else code
            mail.Subject = mail.Subject.replace(f"{{{{{var}}}}}", value)
            mail.HTMLBody = mail.HTMLBody.replace(f"{{{{{var}}}}}", value)
            
        mail.Subject = mail.Subject.replace("{{FECHA}}", date)
        mail.HTMLBody = mail.HTMLBody.replace("{{FECHA}}", date)
        
    def _apply_multi_branch_template(self, mail, branch_info: List[Tuple[str, str]],
                                   date: str):
        """Apply template variables for multi-branch tasks."""
        table = "".join(
            f"<tr><td>{name}</td><td>({code})</td></tr>"
            for name, code in branch_info
        )
        
        if table:
            mail.HTMLBody = mail.HTMLBody.replace(
                "{{SUCURSAL}}", f"<table>{table}</table>"
            )
            branches_text = ", ".join(f"{name} ({code})" for name, code in branch_info)
            mail.Subject = mail.Subject.replace("{{SUCURSAL}}", branches_text)
            mail.Subject = mail.Subject.replace("{{FECHA}}", date)
            
    def _set_email_recipients(self, mail, branch_info: List[Tuple[str, str]]):
        """Set email recipients based on branch codes."""
        recipients = [
            f"{code}{suffix}"
            for _, code in branch_info
            for suffix in self.config["email"]["suffixes"]
        ]
        mail.To = ";".join(recipients)
        
    def _apply_variables(self, mail, variables: dict):
        """Apply variables to email template."""
        for key, value in variables.items():
            mail.Subject = mail.Subject.replace(f"{{{{{key}}}}}", value)
            mail.HTMLBody = mail.HTMLBody.replace(f"{{{{{key}}}}}", value)
            
    def _save_email(self, mail, target_folder: object):
        """Save email to target folder."""
        mail.SentOnBehalfOfName = self.config["email"]["sender"]
        mail.Save()
        if mail.Parent.EntryID != target_folder.EntryID:
            mail.Move(target_folder) 