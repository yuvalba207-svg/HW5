import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QCheckBox,
    QComboBox,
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
from Body import Body
from GraphWindow import GraphWindow


MATERIALS = {
    "Custom": None,
    "Water": 4184.0,
    "Aluminum": 900.0,
    "Copper": 385.0,
    "Iron": 450.0,
}


class HeatTransfer(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.about_window = AboutWindow()
        self.graph_window = GraphWindow(self)

        self.body1 = None
        self.body2 = None
        self.dt = 0.01
        self.time = 0.0
        self.time_history = []
        self.temp1_history = []
        self.temp2_history = []
        self.updating_ui = False

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.timer_method)

        self.setupUI()

    def setupUI(self) -> None:
        self.setWindowTitle("Heat Transfer")
        self.setStyleSheet("""
            QPushButton {
                padding: 6px 12px;
                border-radius: 5px;
                border: 1px solid #888;
                background-color: #f0f0f0;
                font-weight: bold;
            }
            QPushButton:checked {
                background-color: #d9534f;
                color: white;
            }
        """)

        # Body 1 controls
        self.slider1 = QSlider(Qt.Orientation.Vertical)
        self.slider1.setRange(0, 200)
        self.slider1.setValue(200)
        self.slider1.valueChanged.connect(self.left_temperature_changed)

        self.body1_box = QLabel()
        self.body1_box.setMinimumSize(100, 150)

        self.mat1_combo = QComboBox()
        self.mat1_combo.addItems(MATERIALS.keys())
        self.mat1_combo.currentTextChanged.connect(self.material1_changed)

        self.temp1_spin = QDoubleSpinBox()
        self.temp1_spin.setRange(0, 10000)
        self.temp1_spin.setDecimals(1)
        self.temp1_spin.setSuffix(" °C")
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

        self.heater1_spin = QDoubleSpinBox()
        self.heater1_spin.setRange(-5000, 5000)
        self.heater1_spin.setDecimals(1)
        self.heater1_spin.setSuffix(" W")
        self.heater1_spin.setValue(0.0)

        body1_top = QHBoxLayout()
        body1_top.addWidget(self.slider1)
        body1_top.addWidget(self.body1_box)

        body1_grid = QGridLayout()
        body1_grid.addWidget(QLabel("Material"), 0, 0)
        body1_grid.addWidget(self.mat1_combo, 0, 1)
        body1_grid.addWidget(QLabel("Temp."), 1, 0)
        body1_grid.addWidget(self.temp1_spin, 1, 1)
        body1_grid.addWidget(QLabel("Mass"), 2, 0)
        body1_grid.addWidget(self.mass1_spin, 2, 1)
        body1_grid.addWidget(QLabel("H. Cap."), 3, 0)
        body1_grid.addWidget(self.cap1_spin, 3, 1)
        body1_grid.addWidget(QLabel("Heater"), 4, 0)
        body1_grid.addWidget(self.heater1_spin, 4, 1)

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
        self.conductor_bar.setStyleSheet(
            "background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #888, stop:1 #444);"
            "border-radius: 4px;"
        )

        self.auto_stop_cb = QCheckBox("Auto-stop at equilibrium")

        self.start_button = QPushButton("Start")
        self.start_button.setCheckable(True)
        self.start_button.toggled.connect(self.start_stop_button_method)

        self.graphs_button = QPushButton("Graphs")
        self.graphs_button.clicked.connect(self.open_graphs)

        self.about_button = QPushButton("About")
        self.about_button.clicked.connect(self.open_about)

        center_layout = QVBoxLayout()
        center_layout.addWidget(QLabel("Conductivity"))
        center_layout.addWidget(self.cond_spin)
        center_layout.addWidget(self.conductor_bar)
        center_layout.addWidget(self.auto_stop_cb)
        center_layout.addStretch()
        center_layout.addWidget(self.start_button)
        center_layout.addWidget(self.graphs_button)
        center_layout.addWidget(self.about_button)

        # Body 2 controls
        self.slider2 = QSlider(Qt.Orientation.Vertical)
        self.slider2.setRange(0, 200)
        self.slider2.setValue(0)
        self.slider2.valueChanged.connect(self.right_temperature_changed)

        self.body2_box = QLabel()
        self.body2_box.setMinimumSize(100, 150)

        self.mat2_combo = QComboBox()
        self.mat2_combo.addItems(MATERIALS.keys())
        self.mat2_combo.currentTextChanged.connect(self.material2_changed)

        self.temp2_spin = QDoubleSpinBox()
        self.temp2_spin.setRange(0, 10000)
        self.temp2_spin.setDecimals(1)
        self.temp2_spin.setSuffix(" °C")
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

        self.heater2_spin = QDoubleSpinBox()
        self.heater2_spin.setRange(-5000, 5000)
        self.heater2_spin.setDecimals(1)
        self.heater2_spin.setSuffix(" W")
        self.heater2_spin.setValue(0.0)

        body2_top = QHBoxLayout()
        body2_top.addWidget(self.body2_box)
        body2_top.addWidget(self.slider2)

        body2_grid = QGridLayout()
        body2_grid.addWidget(self.mat2_combo, 0, 0)
        body2_grid.addWidget(QLabel("Material"), 0, 1)
        body2_grid.addWidget(self.temp2_spin, 1, 0)
        body2_grid.addWidget(QLabel("Temp."), 1, 1)
        body2_grid.addWidget(self.mass2_spin, 2, 0)
        body2_grid.addWidget(QLabel("Mass"), 2, 1)
        body2_grid.addWidget(self.cap2_spin, 3, 0)
        body2_grid.addWidget(QLabel("H. Cap."), 3, 1)
        body2_grid.addWidget(self.heater2_spin, 4, 0)
        body2_grid.addWidget(QLabel("Heater"), 4, 1)

        body2_layout = QVBoxLayout()
        body2_layout.addLayout(body2_top)
        body2_layout.addLayout(body2_grid)

        main_layout = QHBoxLayout()
        main_layout.addLayout(body1_layout)
        main_layout.addLayout(center_layout)
        main_layout.addLayout(body2_layout)

        self.setLayout(main_layout)

        self.left_temperature_changed()
        self.right_temperature_changed()

    def material1_changed(self, material: str) -> None:
        cap = MATERIALS[material]
        if cap is not None:
            self.cap1_spin.setValue(cap)

    def material2_changed(self, material: str) -> None:
        cap = MATERIALS[material]
        if cap is not None:
            self.cap2_spin.setValue(cap)

    def update_body1_ui(self, temp: float) -> None:
        self.temp1_spin.setValue(temp)
        clamped = max(0.0, min(200.0, temp))
        red = int(clamped * 255 / 200)
        self.body1_box.setStyleSheet(f"background-color: rgb({red}, 0, 0); border-radius: 6px;")

    def update_body2_ui(self, temp: float) -> None:
        self.temp2_spin.setValue(temp)
        clamped = max(0.0, min(200.0, temp))
        red = int(clamped * 255 / 200)
        self.body2_box.setStyleSheet(f"background-color: rgb({red}, 0, 0); border-radius: 6px;")

    def left_temperature_changed(self) -> None:
        if not self.updating_ui:
            self.update_body1_ui(float(self.slider1.value()))

    def right_temperature_changed(self) -> None:
        if not self.updating_ui:
            self.update_body2_ui(float(self.slider2.value()))

    def start_stop_button_method(self, checked: bool) -> None:
        self.start_button.setText("Stop" if checked else "Start")
        if checked:
            self.body1 = Body(
                self.mass1_spin.value(),
                self.cap1_spin.value(),
                self.temp1_spin.value(),
            )
            self.body2 = Body(
                self.mass2_spin.value(),
                self.cap2_spin.value(),
                self.temp2_spin.value(),
            )
            self.time = 0.0
            self.time_history = [self.time]
            self.temp1_history = [self.body1.temperature]
            self.temp2_history = [self.body2.temperature]
            self.timer.start(10)
        else:
            self.timer.stop()

    def timer_method(self) -> None:
        sigma = self.cond_spin.value()
        t1 = self.body1.temperature
        t2 = self.body2.temperature

        # Conduction heat transfer plus external heater power
        dq1 = (sigma * (t2 - t1) + self.heater1_spin.value()) * self.dt
        dq2 = (sigma * (t1 - t2) + self.heater2_spin.value()) * self.dt

        new_t1 = self.body1.add_heat(dq1)
        new_t2 = self.body2.add_heat(dq2)

        self.time += self.dt
        self.time_history.append(self.time)
        self.temp1_history.append(new_t1)
        self.temp2_history.append(new_t2)

        self.updating_ui = True
        self.slider1.setValue(max(0, min(200, round(new_t1))))
        self.update_body1_ui(new_t1)

        self.slider2.setValue(max(0, min(200, round(new_t2))))
        self.update_body2_ui(new_t2)
        self.updating_ui = False

        # Stop automatically if equilibrium checkbox is enabled
        if self.auto_stop_cb.isChecked() and abs(new_t1 - new_t2) < 0.05:
            self.start_button.setChecked(False)

    def open_graphs(self) -> None:
        self.graph_window.show()

    def open_about(self) -> None:
        self.about_window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())