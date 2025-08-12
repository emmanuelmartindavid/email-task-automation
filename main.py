import sys
import logging
import ctypes
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon
from email_manager import EmailManager
from ui_manager import EmailGeneratorUI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('email_generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    try:
        # Set application ID for Windows
        myappid = 'com.bna.migrador.correo.v2'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        
        # Create Qt application
        app = QApplication(sys.argv)
        
        # Initialize email manager
        email_manager = EmailManager()
        
        # Create and show UI
        window = EmailGeneratorUI(email_manager)
        window.show()
        
        # Start event loop
        sys.exit(app.exec_())
        
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main() 