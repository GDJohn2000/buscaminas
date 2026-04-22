import sys
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QSpinBox, QPushButton, QGroupBox, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QPainter, QColor, QPolygon

from game import Board

CELL_SIZE = 35
CELL_COLORS = {
    0: QColor(220, 220, 220),
    1: QColor(0, 0, 255),
    2: QColor(0, 128, 0),
    3: QColor(255, 0, 0),
    4: QColor(0, 0, 128),
    5: QColor(128, 0, 0),
    6: QColor(0, 128, 128),
    7: QColor(0, 0, 0),
    8: QColor(128, 128, 128),
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


class ConfigDialog(QWidget):
    game_started = pyqtSignal(tuple)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Buscaminas - Configuracion")
        self.setFixedSize(350, 380)
        self.setStyleSheet("""
            QWidget {
                background-color: #f0f0f0;
                font-family: Arial;
            }
            QGroupBox {
                border: 2px solid #ccc;
                border-radius: 5px;
                margin-top: 10px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton#presets {
                background-color: #2196F3;
            }
            QPushButton#presets:hover {
                background-color: #1976D2;
            }
            QSpinBox {
                padding: 5px;
                border: 1px solid #ccc;
                border-radius: 3px;
            }
        """)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("Configurar Juego")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        presets_group = QGroupBox("Dificultad Predefinida")
        presets_layout = QVBoxLayout()

        btn_easy = QPushButton("Facil (9x9, 10)")
        btn_easy.setObjectName("presets")
        btn_easy.clicked.connect(lambda: self.set_preset(9, 9, 10))

        btn_medium = QPushButton("Medio (16x16, 40)")
        btn_medium.setObjectName("presets")
        btn_medium.clicked.connect(lambda: self.set_preset(16, 16, 40))

        btn_hard = QPushButton("Dificil (30x16, 99)")
        btn_hard.setObjectName("presets")
        btn_hard.clicked.connect(lambda: self.set_preset(30, 16, 99))

        presets_layout.addWidget(btn_easy)
        presets_layout.addWidget(btn_medium)
        presets_layout.addWidget(btn_hard)
        presets_group.setLayout(presets_layout)
        layout.addWidget(presets_group)

        custom_group = QGroupBox("Personalizado")
        custom_layout = QVBoxLayout()

        grid_layout = QHBoxLayout()
        grid_layout.addWidget(QLabel("Filas:"))
        self.rows_spin = QSpinBox()
        self.rows_spin.setRange(5, 999)
        self.rows_spin.setValue(9)
        self.rows_spin.valueChanged.connect(self._update_max_mines)
        grid_layout.addWidget(self.rows_spin)
        grid_layout.addSpacing(20)
        grid_layout.addWidget(QLabel("Columnas:"))
        self.cols_spin = QSpinBox()
        self.cols_spin.setRange(5, 999)
        self.cols_spin.setValue(9)
        self.cols_spin.valueChanged.connect(self._update_max_mines)
        grid_layout.addWidget(self.cols_spin)
        grid_layout.addStretch()
        custom_layout.addLayout(grid_layout)

        mines_layout = QHBoxLayout()
        mines_layout.addWidget(QLabel("Minas:"))
        self.mines_spin = QSpinBox()
        self.mines_spin.setRange(1, 9999)
        self.mines_spin.setValue(10)
        mines_layout.addWidget(self.mines_spin)
        mines_layout.addStretch()
        custom_layout.addLayout(mines_layout)

        custom_group.setLayout(custom_layout)
        layout.addWidget(custom_group)

        self.play_btn = QPushButton("JUGAR")
        self.play_btn.setFixedHeight(50)
        self.play_btn.clicked.connect(self._start_game)
        layout.addWidget(self.play_btn)

    def set_preset(self, rows, cols, mines):
        self.rows_spin.setValue(rows)
        self.cols_spin.setValue(cols)
        self.mines_spin.setValue(mines)

    def _update_max_mines(self):
        max_mines = (self.rows_spin.value() * self.cols_spin.value()) - 1
        self.mines_spin.setRange(1, max_mines)
        if self.mines_spin.value() > max_mines:
            self.mines_spin.setValue(max_mines)

    def _start_game(self):
        rows = self.rows_spin.value()
        cols = self.cols_spin.value()
        mines = self.mines_spin.value()
        self.game_started.emit((rows, cols, mines))


class GameWidget(QWidget):
    go_back = pyqtSignal()

    def __init__(self, rows, cols, mines):
        super().__init__()
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.board = Board(rows, cols, mines)

        max_width = 1400
        max_height = 900

        cell_w = max_width // cols
        cell_h = (max_height - 60) // rows
        self.cell_size = max(10, min(CELL_SIZE, min(cell_w, cell_h)))

        width = cols * self.cell_size
        height = rows * self.cell_size + 60

        self.setFixedSize(width, height)
        self.setWindowTitle("Buscaminas")
        self.setContextMenuPolicy(Qt.NoContextMenu)

    def contextMenuEvent(self, event):
        event.accept()

    def mousePressEvent(self, event):
        y = event.y()
        if y < 60:
            return QWidget.mousePressEvent(self, event)

        x = event.x()
        col = x // self.cell_size
        row = (y - 60) // self.cell_size

        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return QWidget.mousePressEvent(self, event)

        button = event.button()
        right_click = (button == Qt.RightButton)

        self.board.click(row, col, right_click=right_click)
        self.update()

        if self.board.game_over:
            QTimer.singleShot(100, lambda: QMessageBox.information(
                self, "Fin", "Ganaste!" if self.board.won else "Perdiste!"))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.fillRect(0, 0, self.width(), 60, QColor(180, 180, 180))

        painter.setPen(QColor(255, 0, 0))
        painter.setFont(QFont("Arial", 16, QFont.Bold))
        mines_left = self.board.total_mines - self.board.flag_count
        painter.drawText(15, 38, f"{mines_left:03}")

        if self.board.game_over:
            status = ":(" if not self.board.won else ":D"
        else:
            status = ":)"
        painter.setPen(Qt.black)
        painter.drawText(self.width() // 2 - 20, 38, status)

        painter.setPen(QColor(50, 50, 50))
        painter.setFont(QFont("Arial", 9))
        painter.drawText(self.width() - 120, 38, "[R] Reiniciar")
        painter.drawText(self.width() - 120, 52, "[ESC] Menu")

        for row in range(self.rows):
            for col in range(self.cols):
                self._draw_cell(painter, row, col)

    def _draw_cell(self, painter, row, col):
        cell = self.board.get_cell(row, col)
        x = col * self.cell_size
        y = row * self.cell_size + 60

        if cell.is_revealed:
            if cell.is_mine:
                painter.fillRect(x, y, self.cell_size, self.cell_size, QColor(50, 50, 50))
                painter.setPen(Qt.white)
                painter.drawEllipse(x + 5, y + 5, self.cell_size - 10, self.cell_size - 10)
            else:
                painter.fillRect(x, y, self.cell_size, self.cell_size, QColor(220, 220, 220))
                if cell.neighbor_mines > 0:
                    painter.setPen(CELL_COLORS.get(cell.neighbor_mines, Qt.black))
                    painter.setFont(QFont("Arial", max(8, self.cell_size // 2)))
                    painter.drawText(x, y + self.cell_size - 5, str(cell.neighbor_mines))
        else:
            painter.fillRect(x, y, self.cell_size, self.cell_size, QColor(200, 200, 200))
            painter.setPen(QColor(255, 255, 255))
            painter.drawLine(x, y, x + self.cell_size, y)
            painter.setPen(QColor(128, 128, 128))
            painter.drawLine(x + self.cell_size, y, x + self.cell_size, y + self.cell_size)

            if cell.is_flagged:
                painter.setPen(QColor(255, 100, 100))
                cx = x + self.cell_size // 2
                cy = y + self.cell_size // 2
                size = self.cell_size // 4
                points = QPolygon([
                    QFont(cx - size, cy - size),
                    QFont(cx + size, cy - size // 2),
                    QFont(cx - size, cy + size)
                ])
                painter.setBrush(QColor(255, 100, 100))
                painter.drawPolygon(points)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_R:
            self.board.reset()
            self.update()
        elif event.key() == Qt.Key_Escape:
            self.go_back.emit()


class MainApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Buscaminas")
        self.config_dialog = ConfigDialog()
        self.config_dialog.game_started.connect(self.start_game)
        self.config_dialog.show()

    def start_game(self, config):
        self.game_widget = GameWidget(*config)
        self.game_widget.go_back.connect(self.show_config)
        self.game_widget.show()
        self.config_dialog.hide()

    def show_config(self):
        self.game_widget.close()
        self.config_dialog.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainApp()
    sys.exit(app.exec_())