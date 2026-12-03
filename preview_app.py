"""PyInstaller entry point for the offline studio."""
import sys
from mailflow.desktop import main

if __name__ == "__main__":
    sys.exit(main())
