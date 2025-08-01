from PyQt5.QtWidgets import QMainWindow, QTabWidget
from ui.data_import_tab import DataImportTab
from ui.data_cleaning_tab import DataCleaningTab
from ui.statistics_tab import StatisticsTab
from ui.analysis_tab import AnalysisTab
from ui.visualization_tab import VisualizationTab

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DataTool")
        self.setGeometry(100, 100, 1200, 800)
        
        # Create tabs
        self.tabs = QTabWidget()
        self.data_import_tab = DataImportTab()
        self.data_cleaning_tab = DataCleaningTab()
        self.statistics_tab = StatisticsTab()
        self.analysis_tab = AnalysisTab()
        self.visualization_tab = VisualizationTab()
        
        # Connect data import to other tabs
        self.data_import_tab.data_loaded.connect(self.on_data_loaded)
        
        # Add tabs
        self.tabs.addTab(self.data_import_tab, "Data Import")
        self.tabs.addTab(self.data_cleaning_tab, "Data Cleaning")
        self.tabs.addTab(self.statistics_tab, "Statistics")
        self.tabs.addTab(self.analysis_tab, "Data Analysis")
        self.tabs.addTab(self.visualization_tab, "Visualization")
        
        self.setCentralWidget(self.tabs)
    
    def on_data_loaded(self, data):
        """Called when data is loaded in the import tab"""
        self.data_cleaning_tab.set_data(data)
        self.statistics_tab.set_data(data)
        self.analysis_tab.set_data(data)
        self.visualization_tab.set_data(data) 