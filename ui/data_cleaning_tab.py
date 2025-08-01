from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QTextEdit, QComboBox, QCheckBox, QGroupBox,
                             QMessageBox, QProgressBar, QListWidget, QSplitter, QTableView,
                             QFrame, QScrollArea, QButtonGroup, QRadioButton, QSpinBox, QFileDialog,
                             QLineEdit, QFormLayout, QDialog, QTimeEdit, QDateEdit, QMenu, QAction)
from PyQt5.QtCore import Qt, QAbstractTableModel, QTime, QDate
from PyQt5.QtGui import QKeySequence
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime, time
import re
from collections import deque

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

class CollapsiblePanel(QWidget):
    """Collapsible panel widget for organizing controls"""
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.title = title
        self.is_collapsed = True
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header button
        self.header_button = QPushButton(f"▼ {self.title}")
        self.header_button.setStyleSheet("""
            QPushButton {
                text-align: left;
                padding: 8px;
                background-color: #f0f0f0;
                border: 1px solid #ccc;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        self.header_button.clicked.connect(self.toggle)
        layout.addWidget(self.header_button)
        
        # Content widget
        self.content_widget = QWidget()
        self.content_widget.setVisible(False)
        layout.addWidget(self.content_widget)
        
        self.setLayout(layout)
    
    def set_content_layout(self, layout):
        self.content_widget.setLayout(layout)
    
    def toggle(self):
        self.is_collapsed = not self.is_collapsed
        self.content_widget.setVisible(not self.is_collapsed)
        if self.is_collapsed:
            self.header_button.setText(f"▼ {self.title}")
        else:
            self.header_button.setText(f"▲ {self.title}")

class DateTimeDialog(QDialog):
    """Dialog for setting default time for datetime conversion"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Set Default Time")
        self.setModal(True)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Set default time for datetime conversion:"))
        
        # Time picker
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime(0, 0))  # Default to 00:00
        layout.addWidget(self.time_edit)
        
        # Buttons
        button_layout = QHBoxLayout()
        ok_button = QPushButton("OK")
        cancel_button = QPushButton("Cancel")
        ok_button.clicked.connect(self.accept)
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_time(self):
        time_obj = self.time_edit.time()
        return time(time_obj.hour(), time_obj.minute())

class DataCleaningTab(QWidget):
    def __init__(self):
        super().__init__()
        self.original_data = None
        self.cleaned_data = None
        
        # Undo/Redo functionality
        self.undo_queue = deque(maxlen=3)  # Store last 3 operations
        self.redo_queue = deque(maxlen=3)  # Store last 3 redo operations
        self.operation_count = 0
        
        self.init_ui()
        self.setup_context_menu()
        self.setup_shortcuts()

    def init_ui(self):
        layout = QVBoxLayout()

        # Create splitter for better organization
        splitter = QSplitter(Qt.Horizontal)
        
        # Left side - Controls in scrollable area
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        
        # Data info section
        info_group = QGroupBox("Dataset Information")
        info_layout = QVBoxLayout()
        self.data_info_label = QLabel("No data loaded")
        info_layout.addWidget(self.data_info_label)
        info_group.setLayout(info_layout)
        left_layout.addWidget(info_group)
        
        # Create scrollable area for controls
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout()
        
        # Manual clean panel
        self.manual_clean_panel = CollapsiblePanel("Fill Missing Values")
        manual_layout = QVBoxLayout()

        # Column selection
        self.column_combo = QComboBox()
        self.column_combo.currentTextChanged.connect(self.on_column_selected)
        manual_layout.addWidget(QLabel("Select Column:"))
        manual_layout.addWidget(self.column_combo)

        # Method selection
        self.method_combo = QComboBox()
        self.method_combo.addItems(["Mode", "Mean", "Median", "Linear Regression"])
        manual_layout.addWidget(QLabel("Cleaning Method:"))
        manual_layout.addWidget(self.method_combo)

        # Data type selection for numeric columns
        self.data_type_group = QGroupBox("Data Type for Numeric Values")
        data_type_layout = QVBoxLayout()
        self.int_radio = QRadioButton("Integer (e.g., Age, Count)")
        self.float_radio = QRadioButton("Float (e.g., Price, Score)")
        self.int_radio.setChecked(True)
        data_type_layout.addWidget(self.int_radio)
        data_type_layout.addWidget(self.float_radio)
        self.data_type_group.setLayout(data_type_layout)
        manual_layout.addWidget(self.data_type_group)

        # Apply button
        self.apply_button = QPushButton("Apply to Selected Column")
        self.apply_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        self.apply_button.clicked.connect(self.apply_cleaning)
        manual_layout.addWidget(self.apply_button)

        self.manual_clean_panel.set_content_layout(manual_layout)
        scroll_layout.addWidget(self.manual_clean_panel)

        # Text processing panel
        self.text_processing_panel = CollapsiblePanel("Text Processing")
        text_layout = QVBoxLayout()

        # Convert to lowercase options
        text_layout.addWidget(QLabel("Convert Text to Lowercase:"))
        
        # Single column option
        text_layout.addWidget(QLabel("Single Column:"))
        self.lowercase_column_combo = QComboBox()
        text_layout.addWidget(self.lowercase_column_combo)
        
        self.convert_lowercase_button = QPushButton("Convert Selected Column to Lowercase")
        self.convert_lowercase_button.setStyleSheet("""
            QPushButton {
                background-color: #607D8B;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #455A64;
            }
        """)
        self.convert_lowercase_button.clicked.connect(self.convert_to_lowercase)
        text_layout.addWidget(self.convert_lowercase_button)
        
        # All columns option
        text_layout.addWidget(QLabel("All Text Columns:"))
        self.convert_all_lowercase_button = QPushButton("Convert All Text Columns to Lowercase")
        self.convert_all_lowercase_button.setStyleSheet("""
            QPushButton {
                background-color: #607D8B;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #455A64;
            }
        """)
        self.convert_all_lowercase_button.clicked.connect(self.convert_all_to_lowercase)
        text_layout.addWidget(self.convert_all_lowercase_button)

        self.text_processing_panel.set_content_layout(text_layout)
        scroll_layout.addWidget(self.text_processing_panel)

        # Range filtering panel
        self.range_filter_panel = CollapsiblePanel("Remove Out of Range Data")
        range_layout = QVBoxLayout()

        # Column selection for range filtering
        range_layout.addWidget(QLabel("Select Column:"))
        self.range_column_combo = QComboBox()
        range_layout.addWidget(self.range_column_combo)

        # Min and Max inputs
        range_form = QFormLayout()
        self.min_value_input = QLineEdit()
        self.max_value_input = QLineEdit()
        range_form.addRow("Minimum Value:", self.min_value_input)
        range_form.addRow("Maximum Value:", self.max_value_input)
        range_layout.addLayout(range_form)

        self.filter_range_button = QPushButton("Remove Out of Range Data")
        self.filter_range_button.setStyleSheet("""
            QPushButton {
                background-color: #E91E63;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #C2185B;
            }
        """)
        self.filter_range_button.clicked.connect(self.remove_out_of_range)
        range_layout.addWidget(self.filter_range_button)

        self.range_filter_panel.set_content_layout(range_layout)
        scroll_layout.addWidget(self.range_filter_panel)

        # Placeholder filling panel
        self.placeholder_panel = CollapsiblePanel("Fill Missing Values with Placeholder")
        placeholder_layout = QVBoxLayout()

        # Column selection for placeholder
        placeholder_layout.addWidget(QLabel("Select Column:"))
        self.placeholder_column_combo = QComboBox()
        placeholder_layout.addWidget(self.placeholder_column_combo)

        # Placeholder text input
        placeholder_layout.addWidget(QLabel("Placeholder Text:"))
        self.placeholder_input = QLineEdit()
        self.placeholder_input.setPlaceholderText("Enter placeholder text (e.g., 'N/A', 'Unknown')")
        placeholder_layout.addWidget(self.placeholder_input)

        self.fill_placeholder_button = QPushButton("Fill Missing Values with Placeholder")
        self.fill_placeholder_button.setStyleSheet("""
            QPushButton {
                background-color: #FF5722;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #D84315;
            }
        """)
        self.fill_placeholder_button.clicked.connect(self.fill_with_placeholder)
        placeholder_layout.addWidget(self.fill_placeholder_button)

        self.placeholder_panel.set_content_layout(placeholder_layout)
        scroll_layout.addWidget(self.placeholder_panel)

        # Data type conversion panel
        self.datatype_panel = CollapsiblePanel("Fix Data Types")
        datatype_layout = QVBoxLayout()

        # Column selection for data type conversion
        datatype_layout.addWidget(QLabel("Select Column:"))
        self.datatype_column_combo = QComboBox()
        datatype_layout.addWidget(self.datatype_column_combo)

        # Data type selection
        datatype_layout.addWidget(QLabel("Convert to:"))
        self.datatype_combo = QComboBox()
        self.datatype_combo.addItems(["String", "Integer", "Float", "Datetime (ISO 8601)", "Datetime (Custom)"])
        datatype_layout.addWidget(self.datatype_combo)

        self.convert_datatype_button = QPushButton("Convert Data Type")
        self.convert_datatype_button.setStyleSheet("""
            QPushButton {
                background-color: #673AB7;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #512DA8;
            }
        """)
        self.convert_datatype_button.clicked.connect(self.convert_data_type)
        datatype_layout.addWidget(self.convert_datatype_button)

        self.datatype_panel.set_content_layout(datatype_layout)
        scroll_layout.addWidget(self.datatype_panel)

        # Row removal panel
        self.row_removal_panel = CollapsiblePanel("Remove Empty Rows")
        row_removal_layout = QVBoxLayout()

        # Removal options
        self.remove_all_empty_check = QCheckBox("Remove rows where ALL columns are empty")
        self.remove_any_empty_check = QCheckBox("Remove rows where ANY column is empty")
        
        row_removal_layout.addWidget(self.remove_all_empty_check)
        row_removal_layout.addWidget(self.remove_any_empty_check)

        # Apply row removal button
        self.remove_rows_button = QPushButton("Remove Empty Rows")
        self.remove_rows_button.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        self.remove_rows_button.clicked.connect(self.remove_empty_rows)
        row_removal_layout.addWidget(self.remove_rows_button)

        self.row_removal_panel.set_content_layout(row_removal_layout)
        scroll_layout.addWidget(self.row_removal_panel)

        # Custom removal panel
        self.custom_removal_panel = CollapsiblePanel("Custom Row Removal")
        custom_removal_layout = QVBoxLayout()

        # Column selection for custom removal
        custom_removal_layout.addWidget(QLabel("Select columns for custom removal:"))
        self.custom_columns_list = QListWidget()
        self.custom_columns_list.setSelectionMode(QListWidget.MultiSelection)
        self.custom_columns_list.setMaximumHeight(100)
        custom_removal_layout.addWidget(self.custom_columns_list)

        # Apply custom removal button
        self.custom_remove_button = QPushButton("Remove Rows with Empty Selected Columns")
        self.custom_remove_button.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
        """)
        self.custom_remove_button.clicked.connect(self.custom_remove_rows)
        custom_removal_layout.addWidget(self.custom_remove_button)

        self.custom_removal_panel.set_content_layout(custom_removal_layout)
        scroll_layout.addWidget(self.custom_removal_panel)

        # Download CSV panel
        self.download_panel = CollapsiblePanel("Export Cleaned Data")
        download_layout = QVBoxLayout()

        # Download button
        self.download_button = QPushButton("Download Cleaned Data as CSV")
        self.download_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.download_button.clicked.connect(self.download_csv)
        download_layout.addWidget(self.download_button)

        self.download_panel.set_content_layout(download_layout)
        scroll_layout.addWidget(self.download_panel)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        scroll_layout.addWidget(self.progress_bar)

        scroll_widget.setLayout(scroll_layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        scroll_area.setMaximumWidth(400)
        left_layout.addWidget(scroll_area)

        left_widget.setLayout(left_layout)
        splitter.addWidget(left_widget)

        # Right side - Live data preview
        right_widget = QWidget()
        right_layout = QVBoxLayout()

        # Live preview section
        preview_group = QGroupBox("Live Data Preview")
        preview_layout = QVBoxLayout()
        
        # Preview info
        self.preview_info_label = QLabel("No data to preview")
        preview_layout.addWidget(self.preview_info_label)
        
        # Preview table
        self.preview_table = QTableView()
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.preview_table.customContextMenuRequested.connect(self.show_context_menu)
        preview_layout.addWidget(self.preview_table)
        
        preview_group.setLayout(preview_layout)
        right_layout.addWidget(preview_group)

        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)

        # Set splitter proportions
        splitter.setSizes([400, 800])

        layout.addWidget(splitter)
        self.setLayout(layout)

    def setup_context_menu(self):
        """Setup context menu for right-click"""
        self.context_menu = QMenu(self)
        
        # Undo action
        self.undo_action = QAction("Undo (Ctrl+Z)", self)
        self.undo_action.setShortcut(QKeySequence("Ctrl+Z"))
        self.undo_action.triggered.connect(self.undo)
        self.context_menu.addAction(self.undo_action)
        
        # Redo action
        self.redo_action = QAction("Redo (Ctrl+Y)", self)
        self.redo_action.setShortcut(QKeySequence("Ctrl+Y"))
        self.redo_action.triggered.connect(self.redo)
        self.context_menu.addAction(self.redo_action)

    def setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        # Undo shortcut
        self.undo_shortcut = QAction(self)
        self.undo_shortcut.setShortcut(QKeySequence("Ctrl+Z"))
        self.undo_shortcut.triggered.connect(self.undo)
        self.addAction(self.undo_shortcut)
        
        # Redo shortcut
        self.redo_shortcut = QAction(self)
        self.redo_shortcut.setShortcut(QKeySequence("Ctrl+Y"))
        self.redo_shortcut.triggered.connect(self.redo)
        self.addAction(self.redo_shortcut)

    def show_context_menu(self, position):
        """Show context menu on right-click"""
        self.context_menu.exec_(self.preview_table.mapToGlobal(position))

    def save_state(self, operation_name):
        """Save current state for undo/redo"""
        if self.cleaned_data is not None:
            state = {
                'data': self.cleaned_data.copy(),
                'operation': operation_name,
                'timestamp': self.operation_count
            }
            self.undo_queue.append(state)
            self.operation_count += 1
            # Clear redo queue when new operation is performed
            self.redo_queue.clear()

    def undo(self):
        """Undo last operation"""
        if len(self.undo_queue) > 0:
            # Save current state to redo queue
            if self.cleaned_data is not None:
                redo_state = {
                    'data': self.cleaned_data.copy(),
                    'operation': 'Redo',
                    'timestamp': self.operation_count
                }
                self.redo_queue.append(redo_state)
                self.operation_count += 1
            
            # Restore previous state
            previous_state = self.undo_queue.pop()
            self.cleaned_data = previous_state['data']
            self.update_data_info()
            self.update_preview()
            QMessageBox.information(self, "Undo", f"Undid: {previous_state['operation']}")

    def redo(self):
        """Redo last undone operation"""
        if len(self.redo_queue) > 0:
            # Save current state to undo queue
            if self.cleaned_data is not None:
                undo_state = {
                    'data': self.cleaned_data.copy(),
                    'operation': 'Undo',
                    'timestamp': self.operation_count
                }
                self.undo_queue.append(undo_state)
                self.operation_count += 1
            
            # Restore next state
            next_state = self.redo_queue.pop()
            self.cleaned_data = next_state['data']
            self.update_data_info()
            self.update_preview()
            QMessageBox.information(self, "Redo", f"Redid: {next_state['operation']}")

    def set_data(self, data):
        self.original_data = data.copy() if data is not None else None
        self.cleaned_data = data.copy() if data is not None else None
        self.update_column_list()
        self.update_data_info()
        self.update_preview()

    def update_column_list(self):
        if self.original_data is not None:
            columns = self.original_data.columns.tolist()
            # Update all column combos
            self.column_combo.clear()
            self.lowercase_column_combo.clear()
            self.range_column_combo.clear()
            self.placeholder_column_combo.clear()
            self.datatype_column_combo.clear()
            
            self.column_combo.addItems(columns)
            self.lowercase_column_combo.addItems(columns)
            self.range_column_combo.addItems(columns)
            self.placeholder_column_combo.addItems(columns)
            self.datatype_column_combo.addItems(columns)
            
            # Update custom removal columns list
            self.custom_columns_list.clear()
            self.custom_columns_list.addItems(columns)

    def update_data_info(self):
        if self.cleaned_data is not None:
            info_text = f"Dataset: {len(self.cleaned_data)} rows, {len(self.cleaned_data.columns)} columns"
            self.data_info_label.setText(info_text)
        else:
            self.data_info_label.setText("No data loaded")

    def update_preview(self):
        if self.cleaned_data is not None:
            # Show first 20 rows for preview
            preview_data = self.cleaned_data.head(20)
            model = PandasModel(preview_data)
            self.preview_table.setModel(model)
            
            # Auto-resize columns
            self.preview_table.resizeColumnsToContents()
            
            # Update preview info
            preview_info = f"Showing first 20 rows of {len(self.cleaned_data)} total rows"
            self.preview_info_label.setText(preview_info)
        else:
            self.preview_info_label.setText("No data to preview")

    def on_column_selected(self, column_name):
        if column_name and self.original_data is not None:
            # Auto-detect method based on data type
            dtype = self.original_data[column_name].dtype
            if self.original_data[column_name].dtype == 'object':
                self.method_combo.setCurrentText("Mode")
                self.data_type_group.setVisible(False)
            else:
                self.method_combo.setCurrentText("Mean")
                self.data_type_group.setVisible(True)

    def convert_to_lowercase(self):
        if self.cleaned_data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        column = self.lowercase_column_combo.currentText()
        if not column:
            QMessageBox.warning(self, "Warning", "Please select a column.")
            return

        try:
            # Save state before operation
            self.save_state(f"Convert column '{column}' to lowercase")
            
            # Convert to lowercase
            self.cleaned_data[column] = self.cleaned_data[column].astype(str).str.lower()
            self.update_data_info()
            self.update_preview()
            QMessageBox.information(self, "Success", f"Converted column '{column}' to lowercase!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to convert to lowercase: {str(e)}")

    def convert_all_to_lowercase(self):
        if self.cleaned_data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        try:
            # Save state before operation
            self.save_state("Convert all text columns to lowercase")
            
            # Find text columns and convert to lowercase
            text_columns = self.cleaned_data.select_dtypes(include=['object']).columns
            converted_count = 0
            
            for column in text_columns:
                self.cleaned_data[column] = self.cleaned_data[column].astype(str).str.lower()
                converted_count += 1
            
            self.update_data_info()
            self.update_preview()
            QMessageBox.information(self, "Success", f"Converted {converted_count} text columns to lowercase!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to convert all columns to lowercase: {str(e)}")

    def remove_out_of_range(self):
        if self.cleaned_data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        column = self.range_column_combo.currentText()
        min_val = self.min_value_input.text()
        max_val = self.max_value_input.text()

        if not column:
            QMessageBox.warning(self, "Warning", "Please select a column.")
            return

        if not min_val or not max_val:
            QMessageBox.warning(self, "Warning", "Please enter both minimum and maximum values.")
            return

        try:
            min_val = float(min_val)
            max_val = float(max_val)
            
            # Save state before operation
            self.save_state(f"Remove out of range data from column '{column}'")
            
            initial_rows = len(self.cleaned_data)
            
            # Remove out of range data
            self.cleaned_data = self.cleaned_data[
                (self.cleaned_data[column] >= min_val) & 
                (self.cleaned_data[column] <= max_val)
            ]
            
            removed_count = initial_rows - len(self.cleaned_data)
            self.update_data_info()
            self.update_preview()
            QMessageBox.information(self, "Success", f"Removed {removed_count} rows outside range [{min_val}, {max_val}] from column '{column}'!")
        except ValueError:
            QMessageBox.warning(self, "Error", "Please enter valid numeric values for min and max.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to remove out of range data: {str(e)}")

    def fill_with_placeholder(self):
        if self.cleaned_data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        column = self.placeholder_column_combo.currentText()
        placeholder = self.placeholder_input.text()

        if not column:
            QMessageBox.warning(self, "Warning", "Please select a column.")
            return

        if not placeholder:
            QMessageBox.warning(self, "Warning", "Please enter a placeholder text.")
            return

        try:
            # Save state before operation
            self.save_state(f"Fill missing values in column '{column}' with '{placeholder}'")
            
            # Fill missing values with placeholder
            self.cleaned_data[column].fillna(placeholder, inplace=True)
            self.update_data_info()
            self.update_preview()
            QMessageBox.information(self, "Success", f"Filled missing values in column '{column}' with '{placeholder}'!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to fill with placeholder: {str(e)}")

    def convert_data_type(self):
        if self.cleaned_data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        column = self.datatype_column_combo.currentText()
        target_type = self.datatype_combo.currentText()

        if not column:
            QMessageBox.warning(self, "Warning", "Please select a column.")
            return

        try:
            # Save state before operation
            self.save_state(f"Convert column '{column}' to {target_type}")
            
            if target_type == "String":
                self.cleaned_data[column] = self.cleaned_data[column].astype(str)
            elif target_type == "Integer":
                self.cleaned_data[column] = pd.to_numeric(self.cleaned_data[column], errors='coerce').astype('Int64')
            elif target_type == "Float":
                self.cleaned_data[column] = pd.to_numeric(self.cleaned_data[column], errors='coerce')
            elif target_type == "Datetime (ISO 8601)":
                # Convert to ISO 8601 date format (YYYY-MM-DD)
                self.cleaned_data[column] = self.convert_to_iso_datetime(self.cleaned_data[column])
            elif target_type == "Datetime (Custom)":
                # Ask user for default time
                dialog = DateTimeDialog(self)
                if dialog.exec_() == QDialog.Accepted:
                    default_time = dialog.get_time()
                    self.cleaned_data[column] = self.convert_to_custom_datetime(self.cleaned_data[column], default_time)

            self.update_data_info()
            self.update_preview()
            QMessageBox.information(self, "Success", f"Converted column '{column}' to {target_type}!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to convert data type: {str(e)}")

    def convert_to_iso_datetime(self, series):
        """Convert various date formats to ISO 8601 date format (YYYY-MM-DD)"""
        def parse_date(date_str):
            if pd.isna(date_str):
                return pd.NaT
            
            date_str = str(date_str).strip()
            
            # Try different date formats
            formats = [
                '%d-%m-%Y', '%d/%m/%Y', '%m/%d/%Y',
                '%Y-%m-%d', '%Y/%m/%d',
                '%d-%m-%y', '%d/%m/%y', '%m/%d/%y',
                '%Y-%m-%d %H:%M:%S', '%d-%m-%Y %H:%M:%S',
                '%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M:%S.%f'
            ]
            
            for fmt in formats:
                try:
                    parsed_date = pd.to_datetime(date_str, format=fmt)
                    # Convert to date-only format (YYYY-MM-DD)
                    return parsed_date.date()
                except:
                    continue
            
            return pd.NaT
        
        return series.apply(parse_date)

    def convert_to_custom_datetime(self, series, default_time):
        """Convert to datetime with custom default time"""
        def parse_date_with_time(date_str):
            if pd.isna(date_str):
                return pd.NaT
            
            date_str = str(date_str).strip()
            
            # Try to parse date first
            date_obj = self.convert_to_iso_datetime(pd.Series([date_str])).iloc[0]
            
            if pd.isna(date_obj):
                return pd.NaT
            
            # Combine date with default time
            return pd.Timestamp.combine(date_obj, default_time)
        
        return series.apply(parse_date_with_time)

    def remove_empty_rows(self):
        if self.cleaned_data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        initial_rows = len(self.cleaned_data)

        try:
            if self.remove_all_empty_check.isChecked():
                # Save state before operation
                self.save_state("Remove rows where ALL columns are empty")
                
                # Remove rows where ALL columns are empty
                self.cleaned_data = self.cleaned_data.dropna(how='all')
                removed_count = initial_rows - len(self.cleaned_data)
                QMessageBox.information(self, "Success", f"Removed {removed_count} rows where ALL columns were empty!")

            elif self.remove_any_empty_check.isChecked():
                # Save state before operation
                self.save_state("Remove rows where ANY column is empty")
                
                # Remove rows where ANY column is empty
                self.cleaned_data = self.cleaned_data.dropna(how='any')
                removed_count = initial_rows - len(self.cleaned_data)
                QMessageBox.information(self, "Success", f"Removed {removed_count} rows where ANY column was empty!")

            else:
                QMessageBox.warning(self, "Warning", "Please select a removal option.")
                return

            # Update UI after removal
            self.update_data_info()
            self.update_preview()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to remove empty rows: {str(e)}")

    def custom_remove_rows(self):
        if self.cleaned_data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        selected_columns = [item.text() for item in self.custom_columns_list.selectedItems()]
        if not selected_columns:
            QMessageBox.warning(self, "Warning", "Please select at least one column for custom removal.")
            return

        initial_rows = len(self.cleaned_data)

        try:
            # Save state before operation
            self.save_state(f"Remove rows with empty columns: {', '.join(selected_columns)}")
            
            self.cleaned_data = self.cleaned_data.dropna(subset=selected_columns)
            removed_count = initial_rows - len(self.cleaned_data)
            QMessageBox.information(self, "Success", f"Removed {removed_count} rows where selected columns were empty!")
            self.update_data_info()
            self.update_preview()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to remove custom empty rows: {str(e)}")

    def download_csv(self):
        if self.cleaned_data is None:
            QMessageBox.warning(self, "Warning", "No data to download. Please import and clean data first.")
            return

        try:
            # Open file dialog to save CSV
            file_name, _ = QFileDialog.getSaveFileName(
                self, 
                "Save Cleaned Data as CSV", 
                "cleaned_data.csv", 
                "CSV Files (*.csv);;All Files (*)"
            )
            
            if file_name:
                # Save the cleaned data
                self.cleaned_data.to_csv(file_name, index=False)
                QMessageBox.information(
                    self, 
                    "Success", 
                    f"Cleaned data successfully saved to:\n{file_name}\n\n"
                    f"Dataset: {len(self.cleaned_data)} rows, {len(self.cleaned_data.columns)} columns"
                )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save CSV file: {str(e)}")

    def fill_with_regression(self, column):
        # Use other numerical columns to predict missing values
        numerical_cols = self.original_data.select_dtypes(include=[np.number]).columns.tolist()
        if column in numerical_cols:
            numerical_cols.remove(column)
        
        if len(numerical_cols) > 0:
            # Prepare data for regression
            train_data = self.original_data.dropna(subset=[column])
            if len(train_data) > 0:
                X = train_data[numerical_cols]
                y = train_data[column]
                
                # Train model
                model = LinearRegression()
                model.fit(X, y)
                
                # Predict missing values
                missing_mask = self.original_data[column].isnull()
                if missing_mask.any():
                    X_pred = self.original_data.loc[missing_mask, numerical_cols]
                    predictions = model.predict(X_pred)
                    self.cleaned_data.loc[missing_mask, column] = predictions

    def apply_cleaning(self):
        if self.cleaned_data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        column = self.column_combo.currentText()
        method = self.method_combo.currentText()

        if not column:
            QMessageBox.warning(self, "Warning", "Please select a column.")
            return

        if self.cleaned_data[column].isnull().any():
            # Save state before operation
            self.save_state(f"Apply {method} cleaning to column '{column}'")
            
            if method == "Mode":
                mode_value = self.cleaned_data[column].mode()
                if not mode_value.empty:
                    self.cleaned_data[column].fillna(mode_value[0], inplace=True)
            elif method == "Mean":
                mean_value = self.cleaned_data[column].mean()
                self.cleaned_data[column].fillna(mean_value, inplace=True)
                # Convert to appropriate type based on user selection
                if self.cleaned_data[column].dtype in ['int64', 'float64']:
                    if self.int_radio.isChecked():
                        self.cleaned_data[column] = self.cleaned_data[column].astype('int64')
            elif method == "Median":
                median_value = self.cleaned_data[column].median()
                self.cleaned_data[column].fillna(median_value, inplace=True)
                # Convert to appropriate type based on user selection
                if self.cleaned_data[column].dtype in ['int64', 'float64']:
                    if self.int_radio.isChecked():
                        self.cleaned_data[column] = self.cleaned_data[column].astype('int64')
            elif method == "Linear Regression":
                try:
                    self.fill_with_regression(column)
                    # Convert to appropriate type based on user selection
                    if self.cleaned_data[column].dtype in ['int64', 'float64']:
                        if self.int_radio.isChecked():
                            self.cleaned_data[column] = self.cleaned_data[column].astype('int64')
                except Exception as e:
                    QMessageBox.warning(self, "Error", f"Linear regression failed: {str(e)}")
                    return

            self.update_data_info()
            self.update_preview()
            QMessageBox.information(self, "Success", f"Applied {method} cleaning to column '{column}'!")
        else:
            QMessageBox.information(self, "Info", f"No missing values in column '{column}'")

    def get_cleaned_data(self):
        return self.cleaned_data 