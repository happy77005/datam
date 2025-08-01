from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QTableView, QTextEdit, QMessageBox)
from PyQt5.QtCore import Qt, QAbstractTableModel, pyqtSignal
import pandas as pd
import os
import tkinter as tk
from tkinter import filedialog

class PandasModel(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data

    def rowCount(self, parent):
        return len(self._data)

    def columnCount(self, parent):
        return len(self._data.columns)

    def data(self, index, role):
        if role == Qt.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]
            return str(value)
        return None

    def headerData(self, section, orientation, role):
        if role == Qt.DisplayRole:
            if orientation == Qt.Horizontal:
                return str(self._data.columns[section])
            if orientation == Qt.Vertical:
                return str(self._data.index[section])
        return None

class DataImportTab(QWidget):
    data_loaded = pyqtSignal(object)  # Signal to emit when data is loaded
    
    def __init__(self):
        super().__init__()
        self.data = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # File selection section
        file_layout = QHBoxLayout()
        self.file_label = QLabel("No file selected")
        self.browse_button = QPushButton("Browse CSV")
        self.browse_button.clicked.connect(self.browse_file)
        file_layout.addWidget(self.file_label)
        file_layout.addWidget(self.browse_button)
        layout.addLayout(file_layout)

        # Data info section
        self.info_label = QLabel("Upload a CSV file to get started")
        layout.addWidget(self.info_label)

        # Preview table
        self.table_view = QTableView()
        layout.addWidget(QLabel("Preview (First 50 rows):"))
        layout.addWidget(self.table_view)

        self.setLayout(layout)

    def browse_file(self):
        # Create a root Tkinter window (hidden)
        root = tk.Tk()
        root.withdraw()  # Hide the root window
        
        # Open file dialog using Tkinter
        file_name = filedialog.askopenfilename(
            title="Open CSV File",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        
        # Destroy the root window
        root.destroy()
        
        if file_name:
            try:
                self.data = pd.read_csv(file_name)
                self.file_label.setText(os.path.basename(file_name))
                self.update_preview()
                self.update_info()
                self.data_loaded.emit(self.data)  # Emit signal when data is loaded
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load CSV file: {str(e)}")

    def update_preview(self):
        if self.data is not None:
            preview_data = self.data.head(50)
            model = PandasModel(preview_data)
            self.table_view.setModel(model)

    def update_info(self):
        if self.data is not None:
            info_text = f"Dataset loaded: {len(self.data)} rows, {len(self.data.columns)} columns"
            self.info_label.setText(info_text)

    def get_data(self):
        return self.data 