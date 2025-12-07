"""
Контроллер главного меню
"""
import sys
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout,
                             QPushButton, QLabel, QApplication)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
import os

from .main_window import MainWindow


class MenuWindow(QMainWindow):
    """Окно главного меню"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Заселение в студенческом общежитии")
        self.setFixedSize(500, 400)

        # Установка иконки
        self.set_window_icon()

        self.init_ui()

    def set_window_icon(self):
        """Установка иконки окна"""
        icon_paths = [
            "static/icon.jpg",
            "static/icon.png",
            "icon.jpg",
            "icon.png"
        ]

        for path in icon_paths:
            if os.path.exists(path):
                try:
                    self.setWindowIcon(QIcon(path))
                    print(f"✅ Иконка загружена: {path}")
                    break
                except:
                    pass

    def init_ui(self):
        """Инициализация интерфейса"""
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Основной layout
        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Заголовок
        title_label = QLabel("Система заселения студентов")
        title_label.setFont(QFont("Arial", 20, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin: 30px;")
        layout.addWidget(title_label)

        # Подзаголовок
        subtitle_label = QLabel("Управление общежитием")
        subtitle_label.setFont(QFont("Arial", 14))
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setStyleSheet("color: #7f8c8d; margin-bottom: 50px;")
        layout.addWidget(subtitle_label)

        # Кнопка "Далее"
        self.btn_next = QPushButton("Начать работу →")
        self.btn_next.setFont(QFont("Arial", 12))
        self.btn_next.setFixedHeight(50)
        self.btn_next.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1c6ea4;
            }
        """)
        self.btn_next.clicked.connect(self.handle_next)
        layout.addWidget(self.btn_next)

        # Кнопка "Выход"
        self.btn_quit = QPushButton("Выход")
        self.btn_quit.setFont(QFont("Arial", 12))
        self.btn_quit.setFixedHeight(50)
        self.btn_quit.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:pressed {
                background-color: #a93226;
            }
        """)
        self.btn_quit.clicked.connect(self.handle_quit)
        layout.addWidget(self.btn_quit)

        # Отступ
        layout.addStretch()

        # Автор
        author_label = QLabel("© Разработано для учебного проекта")
        author_label.setFont(QFont("Arial", 9))
        author_label.setAlignment(Qt.AlignCenter)
        author_label.setStyleSheet("color: #95a5a6; margin-top: 30px;")
        layout.addWidget(author_label)

    def handle_next(self):
        """Обработчик кнопки 'Начать работу'"""
        self.hide()
        self.main_window = MainWindow()
        self.main_window.show()

    def handle_quit(self):
        """Обработчик кнопки 'Выход'"""
        QApplication.quit()
        sys.exit(0)