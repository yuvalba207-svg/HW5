import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QDoubleSpinBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from About import AboutWindow


class HeatTransfer(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.about_window = AboutWindow()
        self.graph_window = None
        self.setupUI()

    def setupUI(self) -> None:
        self.setWindowTitle("Heat Transfer")

        # Body 1 controls
        self.slider1 = QSlider(Qt.Orientation.Vertical)
        self.slider1.setRange(0, 255)
        self.slider1.setValue(200)

        self.body1_box = QLabel()
        self.body1_box.setMinimumSize(100, 150)
        self.body1_box.setStyleSheet("background-color: rgb(255, 0, 0);")

        self.temp1_spin = QDoubleSpinBox()
        self.temp1_spin.setRange(0, 255)
        self.temp1_spin.setDecimals(1)
        self.temp1_spin.setSuffix(" °C")
        self.temp1_spin.setValue(200.0)
        self.temp1_spin.setReadOnly(True)
        self.temp1_spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.temp1_spin.setStyleSheet("background-color: lightgray;")

        self.mass1_spin = QDoubleSpinBox()
        self.mass1_spin.setRange(0.01, 10000)
        self.mass1_spin.setDecimals(2)
        self.mass1_spin.setSuffix(" kg")
        self.mass1_spin.setValue(10.0)

        self.cap1_spin = QDoubleSpinBox()
        self.cap1_spin.setRange(0.01, 10000)
        self.cap1_spin.setDecimals(2)
        self.cap1_spin.setSuffix(" J/kg°C")
        self.cap1_spin.setValue(0.4)

        body1_top = QHBoxLayout()
        body1_top.addWidget(self.slider1)
        body1_top.addWidget(self.body1_box)

        body1_grid = QGridLayout()
        body1_grid.addWidget(QLabel("Temp."), 0, 0)
        body1_grid.addWidget(self.temp1_spin, 0, 1)
        body1_grid.addWidget(QLabel("Mass"), 1, 0)
        body1_grid.addWidget(self.mass1_spin, 1, 1)
        body1_grid.addWidget(QLabel("H. Cap."), 2, 0)
        body1_grid.addWidget(self.cap1_spin, 2, 1)

        body1_layout = QVBoxLayout()
        body1_layout.addLayout(body1_top)
        body1_layout.addLayout(body1_grid)

        # Center controls
        self.cond_spin = QDoubleSpinBox()
        self.cond_spin.setRange(0.01, 10000)
        self.cond_spin.setDecimals(2)
        self.cond_spin.setSuffix(" J/s°C")
        self.cond_spin.setValue(1.0)

        self.conductor_bar = QLabel()
        self.conductor_bar.setFixedHeight(25)
        self.conductor_bar.setMinimumWidth(120)
        self.conductor_bar.setStyleSheet("background-color: gray;")

        self.start_button = QPushButton("Start")
        self.start_button.setCheckable(True)
        self.start_button.toggled.connect(self.toggle_start)

        self.graphs_button = QPushButton("Graphs")
        self.about_button = QPushButton("About")
        self.about_button.clicked.connect(self.open_about)

        center_layout = QVBoxLayout()
        center_layout.addWidget(QLabel("Conductivity"))
        center_layout.addWidget(self.cond_spin)
        center_layout.addWidget(self.conductor_bar)
        center_layout.addStretch()
        center_layout.addWidget(self.start_button)
        center_layout.addWidget(self.graphs_button)
        center_layout.addWidget(self.about_button)

        # Body 2 controls
        self.slider2 = QSlider(Qt.Orientation.Vertical)
        self.slider2.setRange(0, 255)
        self.slider2.setValue(0)

        self.body2_box = QLabel()
        self.body2_box.setMinimumSize(100, 150)
        self.body2_box.setStyleSheet("background-color: rgb(0, 0, 0);")

        self.temp2_spin = QDoubleSpinBox()
        self.temp2_spin.setRange(0, 255)
        self.temp2_spin.setDecimals(1)
        self.temp2_spin.setSuffix(" °C")
        self.temp2_spin.setValue(0.0)
        self.temp2_spin.setReadOnly(True)
        self.temp2_spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.temp2_spin.setStyleSheet("background-color: lightgray;")

        self.mass2_spin = QDoubleSpinBox()
        self.mass2_spin.setRange(0.01, 10000)
        self.mass2_spin.setDecimals(2)
        self.mass2_spin.setSuffix(" kg")
        self.mass2_spin.setValue(10.0)

        self.cap2_spin = QDoubleSpinBox()
        self.cap2_spin.setRange(0.01, 10000)
        self.cap2_spin.setDecimals(2)
        self.cap2_spin.setSuffix(" J/kg°C")
        self.cap2_spin.setValue(0.4)

        body2_top = QHBoxLayout()
        body2_top.addWidget(self.body2_box)
        body2_top.addWidget(self.slider2)

        body2_grid = QGridLayout()
        body2_grid.addWidget(self.temp2_spin, 0, 0)
        body2_grid.addWidget(QLabel("Temp."), 0, 1)
        body2_grid.addWidget(self.mass2_spin, 1, 0)
        body2_grid.addWidget(QLabel("Mass"), 1, 1)
        body2_grid.addWidget(self.cap2_spin, 2, 0)
        body2_grid.addWidget(QLabel("H. Cap."), 2, 1)

        body2_layout = QVBoxLayout()
        body2_layout.addLayout(body2_top)
        body2_layout.addLayout(body2_grid)

        main_layout = QHBoxLayout()
        main_layout.addLayout(body1_layout)
        main_layout.addLayout(center_layout)
        main_layout.addLayout(body2_layout)

        self.setLayout(main_layout)

    def toggle_start(self, checked: bool) -> None:
        self.start_button.setText("Stop" if checked else "Start")

    def open_about(self) -> None:
        self.about_window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())