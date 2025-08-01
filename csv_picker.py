import sys
import os
import pandas as pd
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QFileDialog, QTextEdit, 
                             QTableView, QMessageBox, QWidget, QGroupBox)
from PyQt5.QtCore import Qt, QAbstractTableModel

class PandasModel(QAbstractTableModel):
    """Model for displaying pandas DataFrame in QTableView"""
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

class CSVFilePicker(QMainWindow):
    def __init__(self):
        super().__init__()
        self.data = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("CSV File Picker - DataTool")
        self.setGeometry(100, 100, 1000, 700)

        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        layout = QVBoxLayout()

        # File selection section
        file_group = QGroupBox("File Selection")
        file_layout = QVBoxLayout()

        # File info
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("font-weight: bold; color: #666;")
        file_layout.addWidget(self.file_label)

        # Browse button
        self.browse_button = QPushButton("Browse CSV File")
        self.browse_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.browse_button.clicked.connect(self.browse_file)
        file_layout.addWidget(self.browse_button)

        file_group.setLayout(file_layout)
        layout.addWidget(file_group)

        # Data information section
        info_group = QGroupBox("Data Information")
        info_layout = QVBoxLayout()
        
        self.info_text = QTextEdit()
        self.info_text.setMaximumHeight(150)
        self.info_text.setPlainText("Upload a CSV file to see data information")
        info_layout.addWidget(self.info_text)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # Data preview section
        preview_group = QGroupBox("Data Preview (First 50 rows)")
        preview_layout = QVBoxLayout()
        
        self.table_view = QTableView()
        preview_layout.addWidget(self.table_view)
        
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)

        central_widget.setLayout(layout)

    def browse_file(self):
        """Open file dialog to select CSV file"""
        file_name, _ = QFileDialog.getOpenFileName(
            self, 
            "Select CSV File", 
            "", 
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if file_name:
            try:
                # Read CSV file
                self.data = pd.read_csv(file_name)
                
                # Update file label
                self.file_label.setText(f"File: {os.path.basename(file_name)}")
                self.file_label.setStyleSheet("font-weight: bold; color: #4CAF50;")
                
                # Update data information
                self.update_data_info()
                
                # Update preview table
                self.update_preview()
                
                # Show success message
                QMessageBox.information(
                    self, 
                    "Success", 
                    f"CSV file loaded successfully!\n\n"
                    f"Rows: {len(self.data)}\n"
                    f"Columns: {len(self.data.columns)}\n"
                    f"File: {os.path.basename(file_name)}"
                )
                
            except Exception as e:
                QMessageBox.critical(
                    self, 
                    "Error", 
                    f"Failed to load CSV file:\n{str(e)}"
                )

    def update_data_info(self):
        """Update the data information display"""
        if self.data is not None:
            info = []
            info.append("=== DATASET INFORMATION ===")
            info.append(f"Shape: {self.data.shape[0]} rows × {self.data.shape[1]} columns")
            info.append(f"Memory Usage: {self.data.memory_usage(deep=True).sum() / 1024:.2f} KB")
            info.append("")
            
            info.append("=== COLUMN INFORMATION ===")
            for col in self.data.columns:
                dtype = self.data[col].dtype
                missing = self.data[col].isnull().sum()
                unique = self.data[col].nunique()
                
                info.append(f"📋 {col}:")
                info.append(f"   Type: {dtype}")
                info.append(f"   Missing: {missing} ({missing/len(self.data)*100:.1f}%)")
                info.append(f"   Unique: {unique}")
                
                if dtype in ['int64', 'float64']:
                    info.append(f"   Range: {self.data[col].min()} to {self.data[col].max()}")
                    info.append(f"   Mean: {self.data[col].mean():.2f}")
                
                info.append("")
            
            self.info_text.setPlainText("\n".join(info))

    def update_preview(self):
        """Update the data preview table"""
        if self.data is not None:
            # Show first 50 rows
            preview_data = self.data.head(50)
            model = PandasModel(preview_data)
            self.table_view.setModel(model)
            
            # Auto-resize columns
            self.table_view.resizeColumnsToContents()

def main():
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show the main window
    window = CSVFilePicker()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main() 