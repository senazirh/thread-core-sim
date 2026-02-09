import sys
import subprocess
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout, QFrame
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPalette, QColor


class MainMenu(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simülasyon Ana Sayfası")
        self.resize(400, 300)

        # Ana pencere için merkezleme ve layout
        self.setGeometry(100, 100, 400, 300)
        self.setStyleSheet("background-color: #f0f0f0;")  # Arka plan rengi

        layout = QVBoxLayout(self)

        # Çerçeve için stil
        frame = QFrame(self)
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 25px;
                padding: 30px;
            }
        """)

        # Butonları içine yerleştirmek için layout
        button_layout = QVBoxLayout(frame)

        # Hız Simülasyonu Butonu
        self.hiz_button = QPushButton("Hız Simülasyonu", self)
        self.hiz_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border-radius: 10px;
                padding: 60px;
                font-size: 45px;
                border: none;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.hiz_button.clicked.connect(self.run_hiz_simulation)

        # Dağılım Simülasyonu Butonu
        self.dagilim_button = QPushButton("Dağılım Simülasyonu", self)
        self.dagilim_button.setStyleSheet("""
            QPushButton {
                background-color: #008CBA;
                color: white;
                border-radius: 10px;
                padding: 60px;
                font-size: 45px;
                border: none;
            }
            QPushButton:hover {
                background-color: #007bb5;
            }
        """)
        self.dagilim_button.clicked.connect(self.run_dagilim_simulation)

        # Butonları layout'a ekle
        button_layout.addWidget(self.hiz_button)
        button_layout.addWidget(self.dagilim_button)

        # Çerçeveyi ana layout'a ekle
        layout.addWidget(frame)

        # Merkezleme
        layout.setAlignment(Qt.AlignCenter)

    def run_hiz_simulation(self):
        subprocess.Popen(["python", "hiz_simulasyon.py"])

    def run_dagilim_simulation(self):
        subprocess.Popen(["python", "dagilim_simulasyon.py"])


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainMenu()
    window.show()
    sys.exit(app.exec_())