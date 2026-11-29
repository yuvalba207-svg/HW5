import csv
import os

from PySide6.QtCharts import QChart, QChartView, QLineSeries, QValueAxis
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class GraphWindow(QWidget):
    def __init__(self, main_window: QWidget) -> None:
        super().__init__()
        self.main_window = main_window
        self.setupUI()

    def setupUI(self) -> None:
        self.setWindowTitle("Graph Window")
        self.resize(550, 380)

        self.chart = QChart()
        self.chart.legend().setVisible(True)
        self.chart.legend().setAlignment(Qt.AlignmentFlag.AlignTop)

        self.axis_x = QValueAxis()
        self.axis_x.setTitleText("Time (s)")
        self.axis_x.setRange(0, 10)

        self.axis_y = QValueAxis()
        self.axis_y.setTitleText("Temperature (°C)")
        self.axis_y.setRange(0, 200)

        self.chart.addAxis(self.axis_x, Qt.AlignmentFlag.AlignBottom)
        self.chart.addAxis(self.axis_y, Qt.AlignmentFlag.AlignLeft)

        self.chart_view = QChartView(self.chart)
        self.chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)

        self.body_combo = QComboBox()
        self.body_combo.addItems(["Body 1", "Body 2"])

        self.draw_button = QPushButton("Draw")
        self.draw_button.clicked.connect(self.draw_graph)

        self.clear_button = QPushButton("Clear")
        self.clear_button.clicked.connect(self.clear_graph)

        self.export_button = QPushButton("Export to CSV")
        self.export_button.clicked.connect(self.export_to_csv)

        controls_layout = QVBoxLayout()
        controls_layout.addWidget(self.body_combo)
        controls_layout.addWidget(self.draw_button)
        controls_layout.addWidget(self.clear_button)
        controls_layout.addWidget(self.export_button)
        controls_layout.addStretch()

        main_layout = QHBoxLayout()
        main_layout.addWidget(self.chart_view)
        main_layout.addLayout(controls_layout)

        self.setLayout(main_layout)

    def draw_graph(self) -> None:
        time_data = self.main_window.time_history
        if not time_data:
            return

        selected_body = self.body_combo.currentText()
        series = QLineSeries()

        if selected_body == "Body 1":
            series.setName("Body 1")
            series.setColor(QColor("red"))
            temp_data = self.main_window.temp1_history
        else:
            series.setName("Body 2")
            series.setColor(QColor("blue"))
            temp_data = self.main_window.temp2_history

        for t, temp in zip(time_data, temp_data):
            series.append(t, temp)

        self.chart.addSeries(series)
        series.attachAxis(self.axis_x)
        series.attachAxis(self.axis_y)

        # Update X axis max range to fit simulation duration
        self.axis_x.setRange(0, max(time_data))

    def clear_graph(self) -> None:
        self.chart.removeAllSeries()

    def export_to_csv(self) -> None:
        time_data = self.main_window.time_history
        temp1_data = self.main_window.temp1_history
        temp2_data = self.main_window.temp2_history

        if not time_data:
            return

        filename = "heat_transfer_results.csv"
        with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Time (s)", "Body 1 Temperature (°C)", "Body 2 Temperature (°C)"])
            for t, t1, t2 in zip(time_data, temp1_data, temp2_data):
                writer.writerow([round(t, 4), round(t1, 4), round(t2, 4)])

        os.startfile(filename)