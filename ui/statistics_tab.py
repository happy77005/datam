from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QTextEdit, QListWidget, QFileDialog, 
                             QMessageBox, QGroupBox, QCheckBox)
from PyQt5.QtCore import Qt
import pandas as pd
import numpy as np
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

class StatisticsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.data = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Column selection section
        selection_layout = QHBoxLayout()
        
        # Available columns
        available_group = QGroupBox("Available Columns")
        available_layout = QVBoxLayout()
        self.available_list = QListWidget()
        self.available_list.setSelectionMode(QListWidget.MultiSelection)
        available_layout.addWidget(self.available_list)
        available_group.setLayout(available_layout)
        selection_layout.addWidget(available_group)

        # Selected columns
        selected_group = QGroupBox("Selected Columns")
        selected_layout = QVBoxLayout()
        self.selected_list = QListWidget()
        selected_layout.addWidget(self.selected_list)
        selected_group.setLayout(selected_layout)
        selection_layout.addWidget(selected_group)

        layout.addLayout(selection_layout)

        # Control buttons
        button_layout = QHBoxLayout()
        self.calculate_button = QPushButton("Calculate Statistics")
        self.calculate_button.clicked.connect(self.calculate_statistics)
        self.full_report_button = QPushButton("Generate Full Report")
        self.full_report_button.clicked.connect(self.generate_full_report)
        self.export_excel_button = QPushButton("Export to Excel")
        self.export_excel_button.clicked.connect(self.export_to_excel)
        self.export_pdf_button = QPushButton("Export to PDF")
        self.export_pdf_button.clicked.connect(self.export_to_pdf)
        
        button_layout.addWidget(self.calculate_button)
        button_layout.addWidget(self.full_report_button)
        button_layout.addWidget(self.export_excel_button)
        button_layout.addWidget(self.export_pdf_button)
        layout.addLayout(button_layout)

        # Results section
        layout.addWidget(QLabel("Statistical Results:"))
        self.results_text = QTextEdit()
        layout.addWidget(self.results_text)

        self.setLayout(layout)

    def set_data(self, data):
        self.data = data
        self.update_column_list()

    def update_column_list(self):
        if self.data is not None:
            self.available_list.clear()
            self.available_list.addItems(self.data.columns.tolist())

    def calculate_statistics(self):
        if self.data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        selected_items = self.available_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Warning", "Please select at least one column.")
            return

        selected_columns = [item.text() for item in selected_items]
        results = []

        for column in selected_columns:
            results.append(f"\n=== Statistics for {column} ===")
            
            if self.data[column].dtype == 'object':
                # Categorical data
                value_counts = self.data[column].value_counts()
                results.append(f"Mode: {self.data[column].mode().iloc[0] if not self.data[column].mode().empty else 'N/A'}")
                results.append(f"Unique values: {self.data[column].nunique()}")
                results.append(f"Missing values: {self.data[column].isnull().sum()}")
                results.append("Top 5 values:")
                for val, count in value_counts.head().items():
                    results.append(f"  {val}: {count}")
            else:
                # Numerical data
                results.append(f"Mean: {self.data[column].mean():.4f}")
                results.append(f"Median: {self.data[column].median():.4f}")
                results.append(f"Mode: {self.data[column].mode().iloc[0] if not self.data[column].mode().empty else 'N/A'}")
                results.append(f"Variance: {self.data[column].var():.4f}")
                results.append(f"Standard Deviation: {self.data[column].std():.4f}")
                results.append(f"Minimum: {self.data[column].min():.4f}")
                results.append(f"Maximum: {self.data[column].max():.4f}")
                results.append(f"Missing values: {self.data[column].isnull().sum()}")

        self.results_text.setPlainText("\n".join(results))

    def generate_full_report(self):
        if self.data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        results = []
        results.append("=== FULL STATISTICAL REPORT ===\n")
        results.append(f"Dataset shape: {self.data.shape}")
        results.append(f"Total rows: {len(self.data)}")
        results.append(f"Total columns: {len(self.data.columns)}")
        results.append(f"Memory usage: {self.data.memory_usage(deep=True).sum() / 1024:.2f} KB\n")

        for column in self.data.columns:
            results.append(f"\n--- {column} ---")
            results.append(f"Data type: {self.data[column].dtype}")
            results.append(f"Missing values: {self.data[column].isnull().sum()} ({self.data[column].isnull().sum()/len(self.data)*100:.2f}%)")
            
            if self.data[column].dtype == 'object':
                # Categorical statistics
                value_counts = self.data[column].value_counts()
                results.append(f"Unique values: {self.data[column].nunique()}")
                results.append(f"Mode: {self.data[column].mode().iloc[0] if not self.data[column].mode().empty else 'N/A'}")
                results.append("Value distribution (top 10):")
                for val, count in value_counts.head(10).items():
                    percentage = count / len(self.data) * 100
                    results.append(f"  {val}: {count} ({percentage:.2f}%)")
            else:
                # Numerical statistics
                results.append(f"Mean: {self.data[column].mean():.4f}")
                results.append(f"Median: {self.data[column].median():.4f}")
                results.append(f"Mode: {self.data[column].mode().iloc[0] if not self.data[column].mode().empty else 'N/A'}")
                results.append(f"Variance: {self.data[column].var():.4f}")
                results.append(f"Standard Deviation: {self.data[column].std():.4f}")
                results.append(f"Minimum: {self.data[column].min():.4f}")
                results.append(f"Maximum: {self.data[column].max():.4f}")
                results.append(f"Range: {self.data[column].max() - self.data[column].min():.4f}")
                results.append(f"Skewness: {self.data[column].skew():.4f}")
                results.append(f"Kurtosis: {self.data[column].kurtosis():.4f}")

        self.results_text.setPlainText("\n".join(results))

    def export_to_excel(self):
        if self.data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save Excel Report", "", "Excel Files (*.xlsx)"
        )
        if file_name:
            try:
                with pd.ExcelWriter(file_name, engine='openpyxl') as writer:
                    # Write data
                    self.data.to_excel(writer, sheet_name='Data', index=False)
                    
                    # Write statistics
                    stats_data = []
                    for column in self.data.columns:
                        if self.data[column].dtype == 'object':
                            stats_data.append([
                                column, 'Categorical', 
                                self.data[column].mode().iloc[0] if not self.data[column].mode().empty else 'N/A',
                                self.data[column].nunique(),
                                self.data[column].isnull().sum(),
                                f"{self.data[column].isnull().sum()/len(self.data)*100:.2f}%"
                            ])
                        else:
                            stats_data.append([
                                column, 'Numerical',
                                f"{self.data[column].mean():.4f}",
                                f"{self.data[column].std():.4f}",
                                f"{self.data[column].min():.4f}",
                                f"{self.data[column].max():.4f}"
                            ])
                    
                    stats_df = pd.DataFrame(stats_data, columns=['Column', 'Type', 'Mean/Mode', 'Std/Unique', 'Min/Missing', 'Max/Missing%'])
                    stats_df.to_excel(writer, sheet_name='Statistics', index=False)
                
                QMessageBox.information(self, "Success", f"Report saved to {file_name}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save Excel file: {str(e)}")

    def export_to_pdf(self):
        if self.data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save PDF Report", "", "PDF Files (*.pdf)"
        )
        if file_name:
            try:
                doc = SimpleDocTemplate(file_name, pagesize=letter)
                styles = getSampleStyleSheet()
                story = []

                # Title
                title = Paragraph("Data Statistics Report", styles['Title'])
                story.append(title)
                story.append(Paragraph("<br/><br/>", styles['Normal']))

                # Summary table
                summary_data = [['Metric', 'Value']]
                summary_data.append(['Total Rows', str(len(self.data))])
                summary_data.append(['Total Columns', str(len(self.data.columns))])
                summary_data.append(['Memory Usage', f"{self.data.memory_usage(deep=True).sum() / 1024:.2f} KB"])

                summary_table = Table(summary_data)
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 14),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(summary_table)
                story.append(Paragraph("<br/><br/>", styles['Normal']))

                # Column statistics
                for column in self.data.columns:
                    story.append(Paragraph(f"<b>{column}</b>", styles['Heading2']))
                    
                    if self.data[column].dtype == 'object':
                        col_data = [
                            ['Type', 'Categorical'],
                            ['Mode', self.data[column].mode().iloc[0] if not self.data[column].mode().empty else 'N/A'],
                            ['Unique Values', str(self.data[column].nunique())],
                            ['Missing Values', str(self.data[column].isnull().sum())]
                        ]
                    else:
                        col_data = [
                            ['Type', 'Numerical'],
                            ['Mean', f"{self.data[column].mean():.4f}"],
                            ['Median', f"{self.data[column].median():.4f}"],
                            ['Std Dev', f"{self.data[column].std():.4f}"],
                            ['Min', f"{self.data[column].min():.4f}"],
                            ['Max', f"{self.data[column].max():.4f}"]
                        ]

                    col_table = Table(col_data)
                    col_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))
                    story.append(col_table)
                    story.append(Paragraph("<br/>", styles['Normal']))

                doc.build(story)
                QMessageBox.information(self, "Success", f"PDF report saved to {file_name}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save PDF file: {str(e)}") 