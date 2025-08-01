import flet as ft
import pandas as pd
import io
import base64
from typing import Optional

class CSVDataProcessor:
    def __init__(self):
        self.data: Optional[pd.DataFrame] = None
        self.cleaned_data: Optional[pd.DataFrame] = None

    def load_csv_from_bytes(self, file_bytes: bytes) -> bool:
        """Load CSV data from bytes into DataFrame"""
        try:
            self.data = pd.read_csv(io.BytesIO(file_bytes))
            self.cleaned_data = self.data.copy()
            return True
        except Exception as e:
            print(f"Error loading CSV: {e}")
            return False

    def get_data_info(self) -> dict:
        """Get comprehensive data information"""
        if self.data is None:
            return {}
        
        info = {
            "shape": self.data.shape,
            "memory_usage": self.data.memory_usage(deep=True).sum() / 1024,
            "columns": {}
        }
        
        for col in self.data.columns:
            dtype = self.data[col].dtype
            missing = self.data[col].isnull().sum()
            unique = self.data[col].nunique()
            
            col_info = {
                "type": str(dtype),
                "missing": missing,
                "missing_percent": (missing / len(self.data)) * 100,
                "unique": unique
            }
            
            if dtype in ['int64', 'float64']:
                col_info.update({
                    "min": self.data[col].min(),
                    "max": self.data[col].max(),
                    "mean": self.data[col].mean()
                })
            
            info["columns"][col] = col_info
        
        return info

    def clean_data(self, options: dict) -> bool:
        """Clean data based on selected options"""
        if self.data is None:
            return False
        
        try:
            self.cleaned_data = self.data.copy()
            
            for col in self.cleaned_data.columns:
                if self.cleaned_data[col].isnull().any():
                    dtype = self.cleaned_data[col].dtype
                    
                    if options.get("remove_missing", False):
                        # Remove rows with missing values
                        self.cleaned_data = self.cleaned_data.dropna(subset=[col])
                    
                    elif options.get("fill_categorical_mode", False) and dtype == 'object':
                        # Fill categorical with mode
                        mode_value = self.cleaned_data[col].mode()
                        if not mode_value.empty:
                            self.cleaned_data[col].fillna(mode_value[0], inplace=True)
                    
                    elif options.get("fill_numerical_mean", False) and dtype in ['int64', 'float64']:
                        # Fill numerical with mean
                        mean_value = self.cleaned_data[col].mean()
                        self.cleaned_data[col].fillna(mean_value, inplace=True)
                    
                    elif options.get("fill_numerical_median", False) and dtype in ['int64', 'float64']:
                        # Fill numerical with median
                        median_value = self.cleaned_data[col].median()
                        self.cleaned_data[col].fillna(median_value, inplace=True)
            
            return True
        except Exception as e:
            print(f"Error cleaning data: {e}")
            return False

def main(page: ft.Page):
    page.title = "CSV Data Processor - Flet"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_width = 1200
    page.window_height = 800
    page.padding = 20

    # Initialize data processor
    processor = CSVDataProcessor()
    
    # UI Components
    file_picker = ft.FilePicker(
        allowed_extensions=["csv"],
        on_result=lambda e: handle_file_pick(e, processor, data_info_text, preview_table, cleaning_options)
    )
    page.overlay.append(file_picker)
    
    # Data info display
    data_info_text = ft.Text("Upload a CSV file to see data information", size=14)
    
    # Preview table
    preview_table = ft.DataTable(
        columns=[],
        rows=[],
        border=ft.border.all(2, "grey"),
        border_radius=10,
        vertical_lines=ft.border.BorderSide(1, "grey"),
        horizontal_lines=ft.border.BorderSide(1, "grey"),
        column_spacing=20,
    )
    
    # Cleaning options
    cleaning_options = {
        "remove_missing": ft.Checkbox(label="Remove rows with missing values", value=False),
        "fill_categorical_mode": ft.Checkbox(label="Fill categorical with mode", value=False),
        "fill_numerical_mean": ft.Checkbox(label="Fill numerical with mean", value=False),
        "fill_numerical_median": ft.Checkbox(label="Fill numerical with median", value=False),
    }
    
    # Clean data button
    clean_button = ft.ElevatedButton(
        "Clean Data",
        icon=ft.icons.CLEANING_SERVICES,
        on_click=lambda e: handle_clean_data(processor, cleaning_options, cleaned_info_text, cleaned_preview_table)
    )
    
    # Cleaned data info
    cleaned_info_text = ft.Text("Clean data to see results", size=14)
    
    # Cleaned preview table
    cleaned_preview_table = ft.DataTable(
        columns=[],
        rows=[],
        border=ft.border.all(2, "green"),
        border_radius=10,
        vertical_lines=ft.border.BorderSide(1, "green"),
        horizontal_lines=ft.border.BorderSide(1, "green"),
        column_spacing=20,
    )

    def handle_file_pick(e, processor, info_text, table, options):
        if e.files:
            file = e.files[0]
            try:
                # Read file bytes
                with open(file.path, 'rb') as f:
                    file_bytes = f.read()
                
                # Load data
                if processor.load_csv_from_bytes(file_bytes):
                    # Update data info
                    info = processor.get_data_info()
                    update_data_info(info_text, info)
                    
                    # Update preview table
                    update_preview_table(table, processor.data.head(20))
                    
                    # Enable cleaning options
                    for option in options.values():
                        option.disabled = False
                    
                    page.update()
                    
                    # Show success message
                    page.show_snack_bar(
                        ft.SnackBar(
                            content=ft.Text(f"✅ CSV file loaded successfully! {info['shape'][0]} rows, {info['shape'][1]} columns"),
                            action="OK"
                        )
                    )
                else:
                    page.show_snack_bar(
                        ft.SnackBar(
                            content=ft.Text("❌ Failed to load CSV file"),
                            action="OK"
                        )
                    )
            except Exception as ex:
                page.show_snack_bar(
                    ft.SnackBar(
                        content=ft.Text(f"❌ Error: {str(ex)}"),
                        action="OK"
                    )
                )

    def update_data_info(info_text, info):
        if not info:
            info_text.value = "No data loaded"
            return
        
        text_lines = [
            "📊 DATASET INFORMATION",
            f"Shape: {info['shape'][0]} rows × {info['shape'][1]} columns",
            f"Memory Usage: {info['memory_usage']:.2f} KB",
            "",
            "📋 COLUMN INFORMATION"
        ]
        
        for col_name, col_info in info['columns'].items():
            text_lines.append(f"\n🔹 {col_name}:")
            text_lines.append(f"   Type: {col_info['type']}")
            text_lines.append(f"   Missing: {col_info['missing']} ({col_info['missing_percent']:.1f}%)")
            text_lines.append(f"   Unique: {col_info['unique']}")
            
            if 'min' in col_info:
                text_lines.append(f"   Range: {col_info['min']} to {col_info['max']}")
                text_lines.append(f"   Mean: {col_info['mean']:.2f}")
        
        info_text.value = "\n".join(text_lines)

    def update_preview_table(table, data):
        if data is None or data.empty:
            table.columns = []
            table.rows = []
            return
        
        # Create columns
        table.columns = [
            ft.DataColumn(ft.Text(col, weight=ft.FontWeight.BOLD))
            for col in data.columns
        ]
        
        # Create rows
        table.rows = []
        for idx, row in data.iterrows():
            table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(val)))
                        for val in row.values
                    ]
                )
            )

    def handle_clean_data(processor, options, info_text, table):
        # Get selected options
        selected_options = {
            key: option.value 
            for key, option in options.items()
        }
        
        # Clean data
        if processor.clean_data(selected_options):
            # Update cleaned data info
            info = processor.get_data_info()
            update_data_info(info_text, info)
            
            # Update cleaned preview table
            update_preview_table(table, processor.cleaned_data.head(20))
            
            page.update()
            
            # Show success message
            page.show_snack_bar(
                ft.SnackBar(
                    content=ft.Text("✅ Data cleaned successfully!"),
                    action="OK"
                )
            )
        else:
            page.show_snack_bar(
                ft.SnackBar(
                    content=ft.Text("❌ Failed to clean data"),
                    action="OK"
                )
            )

    # Layout
    page.add(
        ft.Column([
            # Header
            ft.Container(
                content=ft.Text(
                    "CSV Data Processor",
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color=ft.colors.BLUE_700
                ),
                alignment=ft.alignment.center,
                margin=ft.margin.only(bottom=20)
            ),
            
            # File upload section
            ft.Card(
                content=ft.Container(
                    content=ft.Column([
                        ft.Text("📁 File Upload", size=20, weight=ft.FontWeight.BOLD),
                        ft.ElevatedButton(
                            "Choose CSV File",
                            icon=ft.icons.UPLOAD_FILE,
                            on_click=lambda _: file_picker.pick_files()
                        ),
                        data_info_text
                    ]),
                    padding=20
                ),
                margin=ft.margin.only(bottom=20)
            ),
            
            # Data preview section
            ft.Card(
                content=ft.Container(
                    content=ft.Column([
                        ft.Text("📊 Data Preview (First 20 rows)", size=20, weight=ft.FontWeight.BOLD),
                        ft.Container(
                            content=preview_table,
                            height=300,
                            scroll=ft.ScrollMode.AUTO
                        )
                    ]),
                    padding=20
                ),
                margin=ft.margin.only(bottom=20)
            ),
            
            # Cleaning options section
            ft.Card(
                content=ft.Container(
                    content=ft.Column([
                        ft.Text("🧹 Data Cleaning Options", size=20, weight=ft.FontWeight.BOLD),
                        ft.Text("Select cleaning options and click 'Clean Data':", size=14, color=ft.colors.GREY_700),
                        ft.Row([
                            ft.Column([option for option in cleaning_options.values()[:2]]),
                            ft.Column([option for option in cleaning_options.values()[2:]])
                        ]),
                        clean_button
                    ]),
                    padding=20
                ),
                margin=ft.margin.only(bottom=20)
            ),
            
            # Cleaned data section
            ft.Card(
                content=ft.Container(
                    content=ft.Column([
                        ft.Text("✨ Cleaned Data", size=20, weight=ft.FontWeight.BOLD),
                        cleaned_info_text,
                        ft.Container(
                            content=cleaned_preview_table,
                            height=300,
                            scroll=ft.ScrollMode.AUTO
                        )
                    ]),
                    padding=20
                )
            )
        ])
    )

if __name__ == "__main__":
    ft.app(target=main) 