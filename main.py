import sys
from cli import main as cli_main

def main():
    if len(sys.argv) > 1:
        # Run CLI if args are provided
        cli_main()
    else:
        # Run GUI
        from PyQt6.QtWidgets import QApplication
        from src.gui.app import MainWindow
        app = QApplication(sys.argv)
        # Apply dark theme using basic style
        app.setStyle("Fusion")
        window = MainWindow()
        window.show()
        sys.exit(app.exec())

if __name__ == "__main__":
    main()
