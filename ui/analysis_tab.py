from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QTextEdit, QComboBox, QListWidget, 
                             QMessageBox, QGroupBox, QSlider, QSpinBox,
                             QCheckBox, QProgressBar)
from PyQt5.QtCore import Qt
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.svm import SVR, SVC
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, r2_score, classification_report
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class AnalysisTab(QWidget):
    def __init__(self):
        super().__init__()
        self.data = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.model = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Model selection section
        model_layout = QHBoxLayout()
        
        # Model selection
        model_group = QGroupBox("Model Selection")
        model_group_layout = QVBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "Linear Regression", "Multiple Linear Regression", 
            "Decision Tree", "Logistic Regression", "SVM", "Random Forest"
        ])
        self.model_combo.currentTextChanged.connect(self.on_model_changed)
        model_group_layout.addWidget(QLabel("Select Model:"))
        model_group_layout.addWidget(self.model_combo)
        model_group.setLayout(model_group_layout)
        model_layout.addWidget(model_group)

        # Data selection
        data_group = QGroupBox("Data Selection")
        data_group_layout = QVBoxLayout()
        
        # Target column
        data_group_layout.addWidget(QLabel("Target Column:"))
        self.target_combo = QComboBox()
        data_group_layout.addWidget(self.target_combo)
        
        # Feature columns
        data_group_layout.addWidget(QLabel("Feature Columns:"))
        self.feature_list = QListWidget()
        self.feature_list.setSelectionMode(QListWidget.MultiSelection)
        data_group_layout.addWidget(self.feature_list)
        
        data_group.setLayout(data_group_layout)
        model_layout.addWidget(data_group)

        layout.addLayout(model_layout)

        # Train-test split section
        split_group = QGroupBox("Train-Test Split")
        split_layout = QHBoxLayout()
        split_layout.addWidget(QLabel("Test Size:"))
        self.split_slider = QSlider(Qt.Horizontal)
        self.split_slider.setMinimum(10)
        self.split_slider.setMaximum(50)
        self.split_slider.setValue(20)
        self.split_slider.valueChanged.connect(self.on_split_changed)
        split_layout.addWidget(self.split_slider)
        self.split_label = QLabel("20%")
        split_layout.addWidget(self.split_label)
        split_group.setLayout(split_layout)
        layout.addWidget(split_group)

        # Control buttons
        button_layout = QHBoxLayout()
        self.train_button = QPushButton("Train Model")
        self.train_button.clicked.connect(self.train_model)
        self.evaluate_button = QPushButton("Evaluate Model")
        self.evaluate_button.clicked.connect(self.evaluate_model)
        self.evaluate_button.setEnabled(False)
        button_layout.addWidget(self.train_button)
        button_layout.addWidget(self.evaluate_button)
        layout.addLayout(button_layout)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # Results section
        results_layout = QHBoxLayout()
        
        # Text results
        text_group = QGroupBox("Model Results")
        text_layout = QVBoxLayout()
        self.results_text = QTextEdit()
        text_layout.addWidget(self.results_text)
        text_group.setLayout(text_layout)
        results_layout.addWidget(text_group)

        # Confusion matrix plot
        plot_group = QGroupBox("Confusion Matrix")
        plot_layout = QVBoxLayout()
        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        plot_layout.addWidget(self.canvas)
        plot_group.setLayout(plot_layout)
        results_layout.addWidget(plot_group)

        layout.addLayout(results_layout)
        self.setLayout(layout)

    def set_data(self, data):
        self.data = data
        self.update_column_lists()

    def update_column_lists(self):
        if self.data is not None:
            # Update target combo
            self.target_combo.clear()
            self.target_combo.addItems(self.data.columns.tolist())
            
            # Update feature list
            self.feature_list.clear()
            self.feature_list.addItems(self.data.columns.tolist())

    def on_model_changed(self):
        # Enable/disable target selection based on model type
        model_name = self.model_combo.currentText()
        if model_name in ["Linear Regression", "Multiple Linear Regression", "Decision Tree", "SVM", "Random Forest"]:
            # These can be both regression and classification
            pass
        elif model_name == "Logistic Regression":
            # Only for classification
            pass

    def on_split_changed(self):
        value = self.split_slider.value()
        self.split_label.setText(f"{value}%")

    def train_model(self):
        if self.data is None:
            QMessageBox.warning(self, "Warning", "No data loaded. Please import data first.")
            return

        target_col = self.target_combo.currentText()
        if not target_col:
            QMessageBox.warning(self, "Warning", "Please select a target column.")
            return

        selected_features = [item.text() for item in self.feature_list.selectedItems()]
        if not selected_features:
            QMessageBox.warning(self, "Warning", "Please select at least one feature column.")
            return

        if target_col in selected_features:
            QMessageBox.warning(self, "Warning", "Target column cannot be in feature columns.")
            return

        try:
            # Prepare data
            X = self.data[selected_features]
            y = self.data[target_col]

            # Handle missing values
            X = X.fillna(X.mean())
            if y.dtype == 'object':
                y = y.fillna(y.mode().iloc[0] if not y.mode().empty else 'Unknown')
            else:
                y = y.fillna(y.mean())

            # Convert categorical to numerical if needed
            X = pd.get_dummies(X, drop_first=True)
            if y.dtype == 'object':
                y = pd.Categorical(y).codes

            # Split data
            test_size = self.split_slider.value() / 100
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y, test_size=test_size, random_state=42
            )

            # Create and train model
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)

            model_name = self.model_combo.currentText()
            self.model = self.create_model(model_name)

            self.progress_bar.setValue(50)
            self.model.fit(self.X_train, self.y_train)
            self.progress_bar.setValue(100)

            self.progress_bar.setVisible(False)
            self.evaluate_button.setEnabled(True)

            QMessageBox.information(self, "Success", "Model trained successfully!")

        except Exception as e:
            self.progress_bar.setVisible(False)
            QMessageBox.critical(self, "Error", f"Training failed: {str(e)}")

    def create_model(self, model_name):
        if model_name == "Linear Regression":
            return LinearRegression()
        elif model_name == "Multiple Linear Regression":
            return LinearRegression()
        elif model_name == "Decision Tree":
            if self.is_classification_problem():
                return DecisionTreeClassifier(random_state=42)
            else:
                return DecisionTreeRegressor(random_state=42)
        elif model_name == "Logistic Regression":
            return LogisticRegression(random_state=42)
        elif model_name == "SVM":
            if self.is_classification_problem():
                return SVC(random_state=42)
            else:
                return SVR()
        elif model_name == "Random Forest":
            if self.is_classification_problem():
                return RandomForestClassifier(n_estimators=100, random_state=42)
            else:
                return RandomForestRegressor(n_estimators=100, random_state=42)
        else:
            return LinearRegression()

    def is_classification_problem(self):
        target_col = self.target_combo.currentText()
        if self.data is None:
            return False
        
        y = self.data[target_col]
        if y.dtype == 'object':
            return True
        elif y.nunique() < 10:  # Assume classification if few unique values
            return True
        else:
            return False

    def evaluate_model(self):
        if self.model is None:
            QMessageBox.warning(self, "Warning", "No model trained. Please train a model first.")
            return

        try:
            # Make predictions
            y_pred = self.model.predict(self.X_test)
            
            # Calculate metrics
            results = []
            results.append("=== MODEL EVALUATION RESULTS ===\n")
            
            if self.is_classification_problem():
                # Classification metrics
                accuracy = accuracy_score(self.y_test, y_pred)
                results.append(f"Accuracy: {accuracy:.4f}")
                
                # Confusion matrix
                cm = confusion_matrix(self.y_test, y_pred)
                results.append(f"\nConfusion Matrix:")
                results.append(str(cm))
                
                # Classification report
                results.append(f"\nClassification Report:")
                results.append(classification_report(self.y_test, y_pred))
                
                # Plot confusion matrix
                self.plot_confusion_matrix(cm)
                
            else:
                # Regression metrics
                r2 = r2_score(self.y_test, y_pred)
                mse = np.mean((self.y_test - y_pred) ** 2)
                rmse = np.sqrt(mse)
                mae = np.mean(np.abs(self.y_test - y_pred))
                
                results.append(f"R² Score: {r2:.4f}")
                results.append(f"Mean Squared Error: {mse:.4f}")
                results.append(f"Root Mean Squared Error: {rmse:.4f}")
                results.append(f"Mean Absolute Error: {mae:.4f}")
                
                # Plot actual vs predicted
                self.plot_regression_results(self.y_test, y_pred)

            self.results_text.setPlainText("\n".join(results))

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Evaluation failed: {str(e)}")

    def plot_confusion_matrix(self, cm):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        im = ax.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
        ax.figure.colorbar(im, ax=ax)
        
        # Add text annotations
        thresh = cm.max() / 2.
        for i in range(cm.shape[0]):
            for j in range(cm.shape[1]):
                ax.text(j, i, format(cm[i, j], 'd'),
                       ha="center", va="center",
                       color="white" if cm[i, j] > thresh else "black")
        
        ax.set_title('Confusion Matrix')
        ax.set_ylabel('True Label')
        ax.set_xlabel('Predicted Label')
        self.canvas.draw()

    def plot_regression_results(self, y_true, y_pred):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        # Scatter plot
        ax.scatter(y_true, y_pred, alpha=0.5)
        
        # Perfect prediction line
        min_val = min(y_true.min(), y_pred.min())
        max_val = max(y_true.max(), y_pred.max())
        ax.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2)
        
        ax.set_xlabel('Actual Values')
        ax.set_ylabel('Predicted Values')
        ax.set_title('Actual vs Predicted Values')
        ax.grid(True, alpha=0.3)
        self.canvas.draw() 