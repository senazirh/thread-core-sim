import sys
import random
from collections import deque
from functools import partial
from PyQt5.QtCore import Qt, QTimer, QRectF, QThread, pyqtSignal, QPropertyAnimation, QPointF
from PyQt5.QtGui import QBrush, QColor, QPainter, QFont
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QHBoxLayout,
    QGraphicsScene, QGraphicsView, QGraphicsObject, QLabel, QScrollArea
)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


# CoreItem sınıfı
class CoreItem(QGraphicsObject):
    def __init__(self, x, y, bit, interval, parent=None):
        super().__init__(parent)
        self.setPos(x, y)
        self.bit = bit
        self.interval = interval
        self.queue = deque()
        self.timer = QTimer(self)
        self.timer.setInterval(self.interval)
        self.timer.timeout.connect(self.update_core)
        self.is_running = False

        # Animasyon özelliği ekle
        self.animation = QPropertyAnimation(self, b"pos")
        self.animation.setDuration(1000)  # 1 saniye süresince hareket eder
        self.animation.setStartValue(QPointF(x, y))
        self.animation.setEndValue(QPointF(x, y - 100))  # Yukarı doğru hareket
        self.animation.setLoopCount(-1)  # Sonsuz döngü

    def paint(self, painter, option, widget):
        # Çekirdeğin görsel temsili
        if self.bit == 2:
            color = QColor(100, 100, 255)  # Mavi
            border_color = QColor(30, 30, 150)
        elif self.bit == 4:
            color = QColor(255, 165, 0)  # Turuncu
            border_color = QColor(150, 80, 0)
        elif self.bit == 8:
            color = QColor(76, 175, 80)  # Yeşil
            border_color = QColor(45, 125, 60)

        # Gölgelendirme efekti
        shadow_color = QColor(0, 0, 0, 100)
        painter.setBrush(shadow_color)
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(5, 5, 120, 50, 15, 15)  # Gölgelendirme

        # Çekirdek kutusu
        painter.setBrush(QBrush(color))
        painter.setPen(border_color)
        painter.drawRoundedRect(0, 0, 120, 50, 15, 15)  # Yuvarlatılmış köşeler

        # Çekirdek adı ve durumu
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont('Arial', 14, QFont.Bold))
        painter.drawText(10, 25, f"{self.bit}-bit CPU")

        # Alt yuvarlakları çiz
        self.draw_data_circles(painter)

    def boundingRect(self):
        return QRectF(0, 0, 120, 50)

    def start(self):
        if not self.is_running:
            self.timer.start()
            self.animation.start()  # Animasyonu başlat
            self.is_running = True

    def stop(self):
        if self.is_running:
            self.timer.stop()
            self.animation.stop()  # Animasyonu durdur
            self.is_running = False

    def update_core(self):
        # Her çekirdek için kuyruğa veri üretme
        value = random.randint(0, 2 ** self.bit - 1)
        self.queue.append(value)

        # Eğer kuyruk 40 öğeye ulaştıysa, hareketi durdur
        if len(self.queue) >= 40:
            self.stop()

    def draw_data_circles(self, painter):
        # Kuyruk verilerini göstermek için yuvarlaklar çiz
        radius = 8  # Yuvarlakların yarıçapı
        gap = 20  # Aralık
        y_position = 60  # Y-koordinatı
        for i, value in enumerate(self.queue):
            x = 10  # Sabit x koordinatı (sol tarafa yerleştirildi)
            y = y_position + i * gap  # Y koordinatını her veriye göre ayarla
            color = QColor(255, 255, 255) if value % 2 == 0 else QColor(255, 255, 0)  # Değere göre renk
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(x, y, radius, radius)


class SimulatorWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Paralel İşlemci Hız Simülatörü")
        self.resize(1000, 800)
        main_layout = QVBoxLayout(self)

        # GPU sahnesi
        self.scene = QGraphicsScene(0, 0, 900, 400)
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.Antialiasing)
        main_layout.addWidget(self.view)

        # Kontroller
        ctrl = QHBoxLayout()
        self.start_btn = QPushButton("Başlat")
        self.stop_btn = QPushButton("Durdur")
        self.bit2_btn = QPushButton("2 Bit CPU")
        self.bit4_btn = QPushButton("4 Bit CPU")
        self.bit8_btn = QPushButton("8 Bit CPU")

        # Butonlara stil ekliyoruz
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; 
                color: white; 
                border: none; 
                padding: 12px 30px;
                font-size: 18px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.2);
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336; 
                color: white; 
                border: none; 
                padding: 12px 30px;
                font-size: 18px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.2);
            }
            QPushButton:hover {
                background-color: #e53935;
            }
        """)
        self.bit2_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3; 
                color: white; 
                border: none; 
                padding: 12px 30px;
                font-size: 18px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.2);
            }
            QPushButton:hover {
                background-color: #1e88e5;
            }
        """)
        self.bit4_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff9800; 
                color: white; 
                border: none; 
                padding: 12px 30px;
                font-size: 18px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.2);
            }
            QPushButton:hover {
                background-color: #fb8c00;
            }
        """)
        self.bit8_btn.setStyleSheet("""
            QPushButton {
                background-color: #9c27b0; 
                color: white; 
                border: none; 
                padding: 12px 30px;
                font-size: 18px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0px 4px 6px rgba(0, 0, 0, 0.2);
            }
            QPushButton:hover {
                background-color: #8e24aa;
            }
        """)

        ctrl.addWidget(self.start_btn)
        ctrl.addWidget(self.stop_btn)
        ctrl.addWidget(self.bit2_btn)
        ctrl.addWidget(self.bit4_btn)
        ctrl.addWidget(self.bit8_btn)
        main_layout.addLayout(ctrl)

        # Kuyruk durumu görselleştirme
        main_layout.addWidget(QLabel("Çekirdek Veri Kuyruk Durumları:"))

        # Kuyruk durumu için layout
        self.queue_layout = QVBoxLayout()

        self.bit2_status = QLabel("2-bit queue: 0 items")
        self.bit4_status = QLabel("4-bit queue: 0 items")
        self.bit8_status = QLabel("8-bit queue: 0 items")
        self.queue_layout.addWidget(self.bit2_status)
        self.queue_layout.addWidget(self.bit4_status)
        self.queue_layout.addWidget(self.bit8_status)

        self.queue_container = QWidget()
        self.queue_container.setLayout(self.queue_layout)
        main_layout.addWidget(self.queue_container)

        # Grafik kanvası
        self.fig = Figure(figsize=(9, 3))
        self.canvas = FigureCanvas(self.fig)
        self.axes = [self.fig.add_subplot(1, 3, i + 1, projection='3d') for i in range(3)]
        main_layout.addWidget(self.canvas)

        # Veri ve çekirdekler
        self.intervals = {2: 1000, 4: 600, 8: 300}
        self.cores = {}
        self.queues = {2: deque(maxlen=40), 4: deque(maxlen=40), 8: deque(maxlen=40)}
        for i, bit in enumerate([2, 4, 8]):
            cpu = CoreItem(150 + i * 300, 100, bit, self.intervals[bit])
            self.scene.addItem(cpu)
            self.cores[bit] = cpu

        # Zamanlayıcılar
        self.produce_timers = {bit: QTimer(self) for bit in [2, 4, 8]}
        for bit, t in self.produce_timers.items():
            t.setInterval(self.intervals[bit])
            t.timeout.connect(partial(self.produce_data, bit))

        self.plot_timer = QTimer(self)
        self.plot_timer.setInterval(200)
        self.plot_timer.timeout.connect(self.update_plots)

        # Bağlantılar
        self.start_btn.clicked.connect(self.start)
        self.stop_btn.clicked.connect(self.stop)
        self.bit2_btn.clicked.connect(partial(self.start_bit, 2))
        self.bit4_btn.clicked.connect(partial(self.start_bit, 4))
        self.bit8_btn.clicked.connect(partial(self.start_bit, 8))

    def start(self):
        # Kuyrukları ve verileri sıfırlama
        for bit in self.queues:
            self.queues[bit].clear()
        for ax, bit in zip(self.axes, [2, 4, 8]):
            ax.clear()
            ax.set_title(f"{bit}-bit CPU")
            ax.set_xlim(0, 40)
            ax.set_ylim(0, 2 ** bit - 1)

        # Seçilen CPU'yu başlat
        self.plot_timer.start()

    def stop(self):
        for core in self.cores.values():
            core.stop()
        for t in self.produce_timers.values():
            t.stop()
        self.plot_timer.stop()

    def start_bit(self, bit):
        # Sadece seçilen CPU'yu ve zamanlayıcısını başlat
        self.queues[bit].clear()
        self.cores[bit].start()
        self.produce_timers[bit].start()

        # Kuyruk durumu güncelle
        self.update_queue_status(bit)

    def produce_data(self, bit):
        # Her çekirdek için bağımsız veri üretme
        if len(self.queues[bit]) >= 40:
            return  # Kuyruk dolduysa veri ekleme
        val = random.randint(0, 2 ** bit - 1)
        self.queues[bit].append(val)
        # Kuyruk durumu güncelle
        self.update_queue_status(bit)

    def update_plots(self):
        # Grafik üzerinde veriyi güncelle
        for ax, bit in zip(self.axes, [2, 4, 8]):
            ax.clear()
            ax.set_title(f"{bit}-bit CPU")
            ax.set_xlim(0, 40)
            ax.set_ylim(0, 2 ** bit - 1)
            ax.plot(list(range(len(self.queues[bit]))), list(self.queues[bit]))
        self.canvas.draw()

    def update_queue_status(self, bit):
        # Kuyruk durumu güncelle
        queue_size = len(self.queues[bit])
        if bit == 2:
            self.bit2_status.setText(f"2-bit queue: {queue_size} items")
        elif bit == 4:
            self.bit4_status.setText(f"4-bit queue: {queue_size} items")
        elif bit == 8:
            self.bit8_status.setText(f"8-bit queue: {queue_size} items")


if _name_ == '_main_':
    app = QApplication(sys.argv)
    window = SimulatorWindow()
    window.show()
    sys.exit(app.exec_())