import sys
import os
import pandas as pd
from PyQt5.QtWidgets import QApplication, QMessageBox
from ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Create main window
    window = MainWindow()
    
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main() 