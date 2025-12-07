"""
Главное окно приложения
"""
import sys
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QTableView, QLineEdit, QLabel,
                             QMessageBox, QTabWidget, QGroupBox, QFormLayout,
                             QHeaderView, QMenuBar, QMenu, QAction, QApplication)
from PyQt5.QtCore import Qt, QAbstractTableModel, QModelIndex
from PyQt5.QtGui import QIcon, QFont, QBrush, QColor
from typing import List, Optional
import os

# Импорты из нашего приложения
from dao import RoomDAO, StudentDAO
from models import Room, Student


class StudentTableModel(QAbstractTableModel):
    """Модель данных для таблицы студентов"""

    def __init__(self, students: List[Student] = None):
        super().__init__()
        self.students = students or []
        self.headers = ["ID", "Фамилия", "Имя", "Отчество", "Пол", "Курс", "Группа", "Комната"]
        self.column_colors = [
            QColor(240, 248, 255),  # ID
            QColor(255, 250, 240),  # Фамилия
            QColor(240, 255, 240),  # Имя
            QColor(255, 245, 238),  # Отчество
            QColor(248, 248, 255),  # Пол
            QColor(245, 255, 250),  # Курс
            QColor(255, 250, 250),  # Группа
            QColor(240, 255, 255)  # Комната
        ]

    def rowCount(self, parent=QModelIndex()):
        return len(self.students)

    def columnCount(self, parent=QModelIndex()):
        return len(self.headers)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or index.row() >= len(self.students):
            return None

        student = self.students[index.row()]
        col = index.column()

        if role == Qt.DisplayRole:
            if col == 0:
                return str(student.id)
            elif col == 1:
                return student.surname
            elif col == 2:
                return student.name
            elif col == 3:
                return student.patronymic or ""
            elif col == 4:
                return student.gender or ""
            elif col == 5:
                return str(student.course)
            elif col == 6:
                return str(student.group)
            elif col == 7:
                return str(student.room.number) if student.room else ""

        elif role == Qt.BackgroundRole:
            if col < len(self.column_colors):
                return QBrush(self.column_colors[col])

        elif role == Qt.TextAlignmentRole:
            if col in [0, 5, 6, 7]:  # Числовые колонки
                return Qt.AlignCenter
            return Qt.AlignLeft

        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self.headers[section]
        return None

    def update_data(self, students: List[Student]):
        self.beginResetModel()
        self.students = students
        self.endResetModel()


class RoomTableModel(QAbstractTableModel):
    """Модель данных для таблицы комнат"""

    def __init__(self, rooms: List[Room] = None):
        super().__init__()
        self.rooms = rooms or []
        self.headers = ["Номер", "Вместимость", "Свободно мест", "Студентов"]
        self.column_colors = [
            QColor(240, 248, 255),  # Номер
            QColor(255, 250, 240),  # Вместимость
            QColor(240, 255, 240),  # Свободно
            QColor(255, 245, 238)  # Студентов
        ]

    def rowCount(self, parent=QModelIndex()):
        return len(self.rooms)

    def columnCount(self, parent=QModelIndex()):
        return len(self.headers)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or index.row() >= len(self.rooms):
            return None

        room = self.rooms[index.row()]
        col = index.column()

        if role == Qt.DisplayRole:
            if col == 0:
                return str(room.number)
            elif col == 1:
                total_capacity = room.capacity + len(room.students)
                return str(total_capacity)
            elif col == 2:
                return str(room.capacity)
            elif col == 3:
                return str(len(room.students))

        elif role == Qt.BackgroundRole:
            if col < len(self.column_colors):
                return QBrush(self.column_colors[col])

        elif role == Qt.TextAlignmentRole:
            return Qt.AlignCenter

        elif role == Qt.ForegroundRole:
            if col == 2 and room.capacity == 0:  # Нет свободных мест
                return QBrush(QColor(255, 0, 0))
            elif col == 2 and room.capacity <= 2:  # Мало свободных мест
                return QBrush(QColor(255, 165, 0))

        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self.headers[section]
        return None

    def update_data(self, rooms: List[Room]):
        self.beginResetModel()
        self.rooms = rooms
        self.endResetModel()


class MainWindow(QMainWindow):
    """Главное окно приложения"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Заселение в студенческом общежитии")
        self.setGeometry(100, 100, 1200, 700)

        # Установка иконки
        self.set_window_icon()

        self.current_student = None
        self.init_ui()
        self.load_data()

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
                    break
                except:
                    pass

    def init_ui(self):
        """Инициализация интерфейса"""
        # Создаем меню
        self.create_menu()

        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Основной layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Создаем вкладки
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # Вкладка студентов
        self.create_student_tab()

        # Вкладка комнат
        self.create_room_tab()

        # Настройка начальных размеров таблиц
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(100, self.initial_table_setup)

    def initial_table_setup(self):
        """Начальная настройка таблиц"""
        self.setup_table_columns()

    def setup_table_columns(self):
        """Настройка размеров колонок - АВТОМАТИЧЕСКОЕ РАСПРЕДЕЛЕНИЕ"""
        # Для таблицы студентов - Stretch для всех колонок
        if hasattr(self, 'student_table') and self.student_table.model():
            header = self.student_table.horizontalHeader()

            # Вариант 1: Все колонки равной ширины
            for i in range(header.count()):
                header.setSectionResizeMode(i, QHeaderView.Stretch)

            # Вариант 2: Первая колонка фиксированная, остальные растягиваются
            # header.setSectionResizeMode(0, QHeaderView.Fixed)  # ID фиксированный
            # header.setSectionResizeMode(0, 50)  # Ширина ID
            # for i in range(1, header.count()):
            #     header.setSectionResizeMode(i, QHeaderView.Stretch)

            self.student_table.verticalHeader().setDefaultSectionSize(30)

        # Для таблицы комнат
        if hasattr(self, 'room_table') and self.room_table.model():
            header = self.room_table.horizontalHeader()
            for i in range(header.count()):
                header.setSectionResizeMode(i, QHeaderView.Stretch)

            self.room_table.verticalHeader().setDefaultSectionSize(30)

    def resize_tables(self):
        """Принудительное обновление размеров таблиц"""
        # Для студенческой таблицы
        if hasattr(self, 'student_table') and self.student_table.model():
            header = self.student_table.horizontalHeader()
            for i in range(self.student_table.model().columnCount()):
                header.setSectionResizeMode(i, QHeaderView.Interactive)

        # Для таблицы комнат
        if hasattr(self, 'room_table') and self.room_table.model():
            header = self.room_table.horizontalHeader()
            for i in range(self.room_table.model().columnCount()):
                header.setSectionResizeMode(i, QHeaderView.Interactive)

        # Восстанавливаем фиксированные размеры
        self.setup_table_columns()

        # Обновление интерфейса
        self.student_table.viewport().update()
        self.room_table.viewport().update()
        self.student_table.updateGeometry()
        self.room_table.updateGeometry()

    def create_menu(self):
        """Создание меню приложения"""
        menubar = self.menuBar()

        # Меню "Файл"
        file_menu = menubar.addMenu('Файл')

        exit_action = QAction('Выход', self)
        exit_action.triggered.connect(self.handle_exit)
        file_menu.addAction(exit_action)

        # Меню "Справка"
        help_menu = menubar.addMenu('Справка')

        about_program_action = QAction('О программе', self)
        about_program_action.triggered.connect(self.handle_about_program)
        help_menu.addAction(about_program_action)

        about_author_action = QAction('Об авторе', self)
        about_author_action.triggered.connect(self.handle_about_author)
        help_menu.addAction(about_author_action)

    def create_student_tab(self):
        """Создание вкладки для работы со студентами"""
        student_tab = QWidget()
        layout = QVBoxLayout()
        student_tab.setLayout(layout)

        # Таблица студентов
        self.student_table = QTableView()
        self.student_table.setSelectionBehavior(QTableView.SelectRows)
        self.student_table.setSelectionMode(QTableView.SingleSelection)
        self.student_table.setAlternatingRowColors(True)
        self.student_table.doubleClicked.connect(self.on_student_selected)
        self.student_table.clicked.connect(self.on_student_selected)
        layout.addWidget(self.student_table)

        # Группа "Данные студента"
        student_group = QGroupBox("Данные студента")
        student_group.setStyleSheet("QGroupBox { font-weight: bold; }")
        student_form = QFormLayout()

        # Поля для ввода
        self.surname_edit = QLineEdit()
        self.surname_edit.setPlaceholderText("Введите фамилию")

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Введите имя")

        self.patronymic_edit = QLineEdit()
        self.patronymic_edit.setPlaceholderText("Введите отчество")

        self.gender_edit = QLineEdit()
        self.gender_edit.setPlaceholderText("М/Ж")

        self.course_edit = QLineEdit()
        self.course_edit.setPlaceholderText("Курс (1-5)")

        self.group_edit = QLineEdit()
        self.group_edit.setPlaceholderText("Номер группы")

        self.room_edit = QLineEdit()
        self.room_edit.setPlaceholderText("Номер комнаты")

        student_form.addRow("Фамилия:", self.surname_edit)
        student_form.addRow("Имя:", self.name_edit)
        student_form.addRow("Отчество:", self.patronymic_edit)
        student_form.addRow("Пол:", self.gender_edit)
        student_form.addRow("Курс:", self.course_edit)
        student_form.addRow("Группа:", self.group_edit)
        student_form.addRow("Комната:", self.room_edit)

        student_group.setLayout(student_form)
        layout.addWidget(student_group)

        # Кнопки для студентов
        button_layout = QHBoxLayout()

        self.add_student_btn = QPushButton("➕ Добавить студента")
        self.add_student_btn.clicked.connect(self.handle_add_student)
        self.add_student_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)

        self.update_student_btn = QPushButton("✏️ Обновить данные")
        self.update_student_btn.clicked.connect(self.handle_update_student)
        self.update_student_btn.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d68910;
            }
        """)

        self.delete_student_btn = QPushButton("🗑️ Удалить студента")
        self.delete_student_btn.clicked.connect(self.handle_delete_student)
        self.delete_student_btn.setStyleSheet("""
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
        """)

        button_layout.addWidget(self.add_student_btn)
        button_layout.addWidget(self.update_student_btn)
        button_layout.addWidget(self.delete_student_btn)
        button_layout.addStretch()

        layout.addLayout(button_layout)

        self.tabs.addTab(student_tab, "👨‍🎓 Студенты")

    def create_room_tab(self):
        """Создание вкладки для работы с комнатами"""
        room_tab = QWidget()
        layout = QVBoxLayout()
        room_tab.setLayout(layout)

        # Таблица комнат
        self.room_table = QTableView()
        self.room_table.setSelectionBehavior(QTableView.SelectRows)
        self.room_table.setSelectionMode(QTableView.SingleSelection)
        self.room_table.setAlternatingRowColors(True)
        layout.addWidget(self.room_table)

        # Группа "Добавить комнату"
        room_group = QGroupBox("Управление комнатами")
        room_group.setStyleSheet("QGroupBox { font-weight: bold; }")
        room_form = QFormLayout()

        self.room_number_edit = QLineEdit()
        self.room_number_edit.setPlaceholderText("Номер комнаты")

        self.room_capacity_edit = QLineEdit()
        self.room_capacity_edit.setPlaceholderText("Вместимость (1-10)")

        room_form.addRow("Номер комнаты:", self.room_number_edit)
        room_form.addRow("Вместимость:", self.room_capacity_edit)

        room_group.setLayout(room_form)
        layout.addWidget(room_group)

        # Кнопки для комнат
        button_layout = QHBoxLayout()

        self.add_room_btn = QPushButton("➕ Добавить комнату")
        self.add_room_btn.clicked.connect(self.handle_add_room)
        self.add_room_btn.setStyleSheet("""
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
        """)

        self.delete_room_btn = QPushButton("🗑️ Удалить комнату")
        self.delete_room_btn.clicked.connect(self.handle_delete_room)
        self.delete_room_btn.setStyleSheet("""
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
        """)

        button_layout.addWidget(self.add_room_btn)
        button_layout.addWidget(self.delete_room_btn)
        button_layout.addStretch()

        layout.addLayout(button_layout)

        self.tabs.addTab(room_tab, "🏠 Комнаты")

    def load_data(self):
        """Загрузка данных из базы данных"""
        try:
            print("📥 Загрузка данных...")

            # Загружаем студентов
            students = StudentDAO.get_all()
            print(f"✅ Загружено студентов: {len(students)}")

            self.student_model = StudentTableModel(students)

            # Сохраняем текущие размеры колонок
            column_widths = []
            if hasattr(self, 'student_table') and self.student_table.model():
                for i in range(self.student_table.model().columnCount()):
                    column_widths.append(self.student_table.columnWidth(i))

            # Устанавливаем новую модель
            self.student_table.setModel(self.student_model)

            # Восстанавливаем размеры колонок
            if column_widths:
                for i, width in enumerate(column_widths):
                    if i < self.student_table.model().columnCount():
                        self.student_table.setColumnWidth(i, width)

            # Загружаем комнаты
            rooms = RoomDAO.get_all()
            print(f"✅ Загружено комнат: {len(rooms)}")

            self.room_model = RoomTableModel(rooms)

            # Сохраняем размеры для комнат
            room_widths = []
            if hasattr(self, 'room_table') and self.room_table.model():
                for i in range(self.room_table.model().columnCount()):
                    room_widths.append(self.room_table.columnWidth(i))

            self.room_table.setModel(self.room_model)

            # Восстанавливаем размеры для комнат
            if room_widths:
                for i, width in enumerate(room_widths):
                    if i < self.room_table.model().columnCount():
                        self.room_table.setColumnWidth(i, width)

            # ФИКС: обновляем таблицы
            self.resize_tables()

        except Exception as e:
            print(f"❌ Ошибка загрузки данных: {e}")
            import traceback
            traceback.print_exc()

            # Создаем пустые модели в случае ошибки
            self.student_model = StudentTableModel([])
            self.student_table.setModel(self.student_model)

            self.room_model = RoomTableModel([])
            self.room_table.setModel(self.room_model)

            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось загрузить данные из БД:\n{str(e)}")

    def on_student_selected(self, index):
        """Обработчик выбора студента в таблице"""
        row = index.row()
        if 0 <= row < len(self.student_model.students):
            student = self.student_model.students[row]
            self.current_student = student
            self.fill_student_fields(student)

    def fill_student_fields(self, student: Student):
        """Заполнение полей данными выбранного студента"""
        self.surname_edit.setText(student.surname)
        self.name_edit.setText(student.name)
        self.patronymic_edit.setText(student.patronymic or "")
        self.gender_edit.setText(student.gender or "")
        self.course_edit.setText(str(student.course))
        self.group_edit.setText(str(student.group))
        self.room_edit.setText(str(student.room.number) if student.room else "")

    def clear_student_fields(self):
        """Очистка полей студента"""
        self.surname_edit.clear()
        self.name_edit.clear()
        self.patronymic_edit.clear()
        self.gender_edit.clear()
        self.course_edit.clear()
        self.group_edit.clear()
        self.room_edit.clear()
        self.current_student = None

    # === ОБРАБОТЧИКИ СОБЫТИЙ ===

    def handle_add_student(self):
        """Добавление нового студента"""
        try:
            # Получаем данные из полей
            surname = self.surname_edit.text().strip()
            name = self.name_edit.text().strip()
            patronymic = self.patronymic_edit.text().strip()
            gender = self.gender_edit.text().strip()

            # Проверка обязательных полей
            if not surname or not name:
                QMessageBox.warning(self, "Ошибка", "Введите фамилию и имя студента!")
                return

            # Проверка числовых полей
            try:
                course = int(self.course_edit.text()) if self.course_edit.text() else 0
                group = int(self.group_edit.text()) if self.group_edit.text() else 0
                room_number = int(self.room_edit.text()) if self.room_edit.text() else 0
            except ValueError:
                QMessageBox.warning(self, "Ошибка", "Курс, группа и номер комнаты должны быть числами!")
                return

            if room_number <= 0:
                QMessageBox.warning(self, "Ошибка", "Введите корректный номер комнаты!")
                return

            # Проверяем существование студента
            if StudentDAO.exists(surname, name):
                QMessageBox.warning(self, "Ошибка",
                                    "Студент с таким именем и фамилией уже существует!")
                return

            # Получаем комнату
            room = RoomDAO.get_by_number(room_number)
            if not room:
                QMessageBox.warning(self, "Ошибка",
                                    f"Комната с номером {room_number} не найдена!")
                return

            # Проверяем наличие свободных мест
            if room.capacity <= 0:
                QMessageBox.warning(self, "Ошибка",
                                    f"В комнате {room_number} нет свободных мест!")
                return

            # Создаем студента
            student = Student(surname, name, patronymic, gender, course, group, room)

            # Добавляем студента в комнату
            if room.add_student(student):
                # Сохраняем студента
                if StudentDAO.save(student):
                    # Обновляем комнату
                    RoomDAO.save(room)

                    # Обновляем интерфейс
                    self.load_data()
                    self.clear_student_fields()

                    # ФИКС: обновляем таблицы
                    self.resize_tables()

                    QMessageBox.information(self, "Успех",
                                            f"Студент {name} {surname} успешно добавлен в комнату {room_number}!")
                else:
                    QMessageBox.critical(self, "Ошибка", "Не удалось сохранить студента в БД!")
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось добавить студента в комнату!")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при добавлении студента:\n{str(e)}")

    def handle_update_student(self):
        """Обновление данных студента"""
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Выберите студента для обновления!")
            return

        try:
            # Получаем новые данные
            surname = self.surname_edit.text().strip()
            name = self.name_edit.text().strip()
            patronymic = self.patronymic_edit.text().strip()
            gender = self.gender_edit.text().strip()

            if not surname or not name:
                QMessageBox.warning(self, "Ошибка", "Введите фамилию и имя!")
                return

            # Числовые поля
            try:
                course = int(self.course_edit.text()) if self.course_edit.text() else 0
                group = int(self.group_edit.text()) if self.group_edit.text() else 0
                new_room_number = int(self.room_edit.text()) if self.room_edit.text() else 0
            except ValueError:
                QMessageBox.warning(self, "Ошибка", "Курс, группа и номер комнаты должны быть числами!")
                return

            # Обновляем данные студента
            self.current_student.surname = surname
            self.current_student.name = name
            self.current_student.patronymic = patronymic
            self.current_student.gender = gender
            self.current_student.course = course
            self.current_student.group = group

            # Проверяем изменилась ли комната
            old_room = self.current_student.room
            if old_room and old_room.number != new_room_number:
                # Получаем новую комнату
                new_room = RoomDAO.get_by_number(new_room_number)
                if not new_room:
                    QMessageBox.warning(self, "Ошибка",
                                        f"Комната {new_room_number} не найдена!")
                    return

                # Проверяем наличие мест в новой комнате
                if new_room.capacity <= 0:
                    QMessageBox.warning(self, "Ошибка",
                                        f"В комнате {new_room_number} нет свободных мест!")
                    return

                # Освобождаем место в старой комнате
                old_room.capacity += 1
                RoomDAO.save(old_room)

                # Занимаем место в новой комнате
                new_room.capacity -= 1
                self.current_student.room = new_room
                RoomDAO.save(new_room)

            # Сохраняем изменения студента
            if StudentDAO.update(self.current_student):
                self.load_data()
                # ФИКС: обновляем таблицы
                self.resize_tables()
                QMessageBox.information(self, "Успех", "Данные студента успешно обновлены!")
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось обновить данные студента!")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при обновлении студента:\n{str(e)}")

    def handle_delete_student(self):
        """Удаление студента"""
        if not self.current_student:
            QMessageBox.warning(self, "Ошибка", "Выберите студента для удаления!")
            return

        # Подтверждение удаления
        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Удалить студента {self.current_student.name} {self.current_student.surname}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            student_id = self.current_student.id

            if StudentDAO.delete(student_id):
                self.load_data()
                self.clear_student_fields()
                # ФИКС: обновляем таблицы
                self.resize_tables()
                QMessageBox.information(self, "Успех", "Студент успешно удален!")
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось удалить студента!")

    def handle_add_room(self):
        """Добавление новой комнаты"""
        try:
            number_text = self.room_number_edit.text().strip()
            capacity_text = self.room_capacity_edit.text().strip()

            if not number_text or not capacity_text:
                QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
                return

            # Преобразуем в числа
            try:
                number = int(number_text)
                capacity = int(capacity_text)
            except ValueError:
                QMessageBox.warning(self, "Ошибка", "Номер и вместимость должны быть числами!")
                return

            if number <= 0 or capacity <= 0:
                QMessageBox.warning(self, "Ошибка", "Номер и вместимость должны быть положительными числами!")
                return

            if capacity > 10:
                QMessageBox.warning(self, "Ошибка", "Вместимость не может быть больше 10!")
                return

            # Проверяем существование комнаты
            existing_room = RoomDAO.get_by_number(number)
            if existing_room:
                QMessageBox.warning(self, "Ошибка", f"Комната с номером {number} уже существует!")
                return

            # Создаем и сохраняем комнату
            room = Room(number, capacity)
            if RoomDAO.save(room):
                # Очищаем поля и обновляем таблицу
                self.room_number_edit.clear()
                self.room_capacity_edit.clear()
                self.load_data()
                # ФИКС: обновляем таблицы
                self.resize_tables()
                QMessageBox.information(self, "Успех", f"Комната {number} успешно добавлена!")
            else:
                QMessageBox.critical(self, "Ошибка", "Не удалось сохранить комнату!")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при добавлении комнаты:\n{str(e)}")

    def handle_delete_room(self):
        """Удаление комнаты"""
        # Получаем выбранную комнату
        current_index = self.room_table.currentIndex()
        if not current_index.isValid():
            QMessageBox.warning(self, "Ошибка", "Выберите комнату для удаления!")
            return

        row = current_index.row()
        if 0 <= row < len(self.room_model.rooms):
            room = self.room_model.rooms[row]

            # Подтверждение удаления
            reply = QMessageBox.question(
                self,
                "Подтверждение удаления",
                f"Удалить комнату {room.number}?\n"
                f"В ней проживает {len(room.students)} студентов.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                if RoomDAO.delete(room.number):
                    self.load_data()
                    # ФИКС: обновляем таблицы
                    self.resize_tables()
                    QMessageBox.information(self, "Успех", "Комната успешно удалена!")
                else:
                    QMessageBox.critical(self, "Ошибка", "Не удалось удалить комнату!")

    def handle_about_program(self):
        """Показ информации о программе"""
        QMessageBox.information(
            self,
            "О программе",
            "Программа 'Заселение в студенческом общежитии'\n\n"
            "Версия: 2.0 (Python/PyQt5)\n\n"
            "Функции:\n"
            "• Управление студентами (добавление, редактирование, удаление)\n"
            "• Управление комнатами общежития\n"
            "• Контроль загрузки комнат\n"
            "• Работа с базой данных SQLite\n\n"
            "© Учебный проект"
        )

    def handle_about_author(self):
        """Показ информации об авторе"""
        QMessageBox.information(
            self,
            "Об авторе",
            "Автор: Kirillow V.A.\n\n"
            "Версия программы: 2.0\n\n"
            "Контактная информация:\n"
            "Email: kirillow@example.com\n\n"
            "Программа разработана в учебных целях.\n"
            "Используемые технологии:\n"
            "• Python 3.x\n"
            "• PyQt5 для интерфейса\n"
            "• SQLAlchemy для работы с БД\n"
            "• SQLite для хранения данных"
        )

    def handle_exit(self):
        """Выход из программы"""
        reply = QMessageBox.question(
            self,
            "Выход",
            "Вы уверены, что хотите выйти?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            QApplication.quit()
            sys.exit(0)