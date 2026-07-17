# Data Axon - Python Desktop Data Analytics Application

A comprehensive desktop application for data import, cleaning, analysis, apply ML analytics and visualization built with PyQt5.

## Features

### Data Import
- Upload CSV files with file browser
- Preview first 50 rows in a table view
- Automatic data loading and validation
- Support for large datasets

### Data Cleaning
- **Auto Clean**: Automatically detects data types and applies appropriate cleaning methods
- **Manual Cleaning**: Select specific columns and cleaning methods
- **Cleaning Methods**:
  - Categorical data: Fill missing values with mode
  - Discrete numerical: Fill missing values with mean
  - Continuous numerical: Fill missing values using linear regression
- Real-time cleaning summary and preview

###  Statistics
- **Selective Analysis**: Choose specific columns for statistical analysis
- **Full Report**: Generate comprehensive statistics for all columns
- **Statistical Measures**:
  - Mean, Median, Mode
  - Variance, Standard Deviation
  - Min, Max, Range
  - Skewness, Kurtosis
- **Export Options**: Save reports as Excel (.xlsx) or PDF

###  Data Analysis (Machine Learning)
- **Model Selection**:
  - Linear Regression
  - Multiple Linear Regression
  - Decision Tree
  - Logistic Regression
  - Support Vector Machine (SVM)
  - Random Forest
- **Features**:
  - Target and feature column selection
  - Configurable train-test split (10-50%)
  - Automatic data preprocessing
  - Model evaluation metrics
- **Evaluation Metrics**:
  - Classification: Accuracy, Confusion Matrix, Classification Report
  - Regression: R² Score, MSE, RMSE, MAE
- **Visualization**: Confusion matrix plots and regression scatter plots

###  Data Visualization
- **Graph Types**:
  - Line Plot
  - Bar Plot
  - Scatter Plot
  - Histogram
  - Box Plot
  - Pie Chart
  - Area Plot
  - Heatmap
- **Customization Options**:
  - Title, header, and description
  - Graph dimensions (width/height)
  - Color selection
  - Axis labels
  - Grid, legend, and data point display
- **Export Options**: Save graphs as PNG or PDF

## Installation

### Prerequisites
- Python 3.7 or higher
- Windows 10/11 (for desktop deployment)

### Setup
1. Clone or download the project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Dependencies
- PyQt5 - GUI framework
- pandas - Data manipulation
- scikit-learn - Machine learning
- matplotlib - Data visualization
- numpy - Numerical computing
- openpyxl - Excel file support
- reportlab - PDF generation

## Usage

### Running the Application
```bash
python main.py
```

### Workflow
1. **Data Import**: Start by uploading a CSV file in the Data Import tab
2. **Data Cleaning**: Use the Data Cleaning tab to handle missing values
3. **Statistics**: Generate statistical summaries in the Statistics tab
4. **Analysis**: Build and evaluate machine learning models in the Data Analysis tab
5. **Visualization**: Create custom graphs in the Visualization tab

### Data Flow
- Data loaded in the Import tab is automatically shared with all other tabs
- Each tab maintains its own state and can work with the data independently
- Export functionality is available in Statistics and Visualization tabs

## Deployment

### PyInstaller Packaging
To create a standalone Windows executable:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```

The executable will be created in the `dist/` folder.

### Requirements for Deployment
- All dependencies listed in `requirements.txt`
- PyInstaller for packaging
- Windows environment for desktop deployment

## Project Structure

```
datatool/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── ui/                    # User interface modules
│   ├── main_window.py     # Main application window
│   ├── data_import_tab.py # Data import functionality
│   ├── data_cleaning_tab.py # Data cleaning functionality
│   ├── statistics_tab.py  # Statistical analysis
│   ├── analysis_tab.py    # Machine learning analysis
│   └── visualization_tab.py # Data visualization
└── core/                  # Core logic modules (future expansion)
```

## Technical Details

### Architecture
- **PyQt5**: Modern GUI framework with tabbed interface
- **Modular Design**: Each functionality is separated into distinct tabs
- **Signal-Slot Communication**: Data flows between tabs using Qt signals
- **Error Handling**: Comprehensive error handling with user-friendly messages

### Data Processing
- **Pandas**: Primary data manipulation library
- **Automatic Type Detection**: Intelligent handling of categorical vs numerical data
- **Missing Value Handling**: Multiple strategies for different data types
- **Data Validation**: Input validation and error checking

### Machine Learning
- **Scikit-learn**: Comprehensive ML library
- **Automatic Preprocessing**: Handles categorical encoding and missing values
- **Model Selection**: Supports both classification and regression tasks
- **Evaluation Metrics**: Appropriate metrics for different problem types

### Visualization
- **Matplotlib**: Professional plotting library
- **Interactive Canvas**: Real-time graph preview
- **Export Options**: High-quality PNG and PDF export
- **Customization**: Extensive styling and formatting options

## Troubleshooting

### Common Issues
1. **Import Errors**: Ensure all dependencies are installed
2. **Memory Issues**: Large datasets may require more RAM
3. **Display Issues**: Some graph types may not work with certain data types
4. **Export Failures**: Check file permissions and disk space

### Performance Tips
- Use smaller datasets for initial testing
- Close other applications when working with large files
- Use appropriate data types for better memory efficiency

## Future Enhancements

- R integration via rpy2 for additional statistical capabilities
- Database connectivity (SQL, NoSQL)
- Real-time data streaming
- Advanced visualization options
- Model persistence and loading
- Batch processing capabilities
- User preferences and settings

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests. 
