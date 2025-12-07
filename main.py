"""
Главный файл приложения
"""
import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont

# Добавляем путь для импорта
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from controllers.menu_controller import MenuWindow
from database import db_manager
from models import Room, Student


def initialize_test_data():
    """Создание тестовых данных при первом запуске"""
    print("🔍 Проверка наличия данных...")

    session = db_manager.get_session()
    try:
        # Проверяем есть ли данные
        rooms_count = session.query(Room).count()
        students_count = session.query(Student).count()

        if rooms_count == 0 and students_count == 0:
            print("📝 Создание тестовых данных...")

            # Создаем комнаты
            rooms = [
                Room(101, 3),
                Room(102, 2),
                Room(103, 4),
                Room(201, 3),
                Room(202, 2)
            ]

            for room in rooms:
                session.add(room)

            session.commit()

            # Создаем студентов
            students = [
                Student("Иванов", "Иван", "Иванович", "М", 2, 201, rooms[0]),
                Student("Петрова", "Мария", "Сергеевна", "Ж", 1, 101, rooms[0]),
                Student("Сидоров", "Алексей", "Петрович", "М", 3, 301, rooms[1]),
                Student("Козлова", "Анна", "Владимировна", "Ж", 2, 202, rooms[2]),
                Student("Смирнов", "Дмитрий", "Александрович", "М", 4, 401, rooms[3])
            ]

            for student in students:
                session.add(student)
                if student.room:
                    student.room.capacity -= 1

            session.commit()
            print(f"✅ Создано: {len(rooms)} комнат, {len(students)} студентов")
        else:
            print(f"✅ Данные найдены: {rooms_count} комнат, {students_count} студентов")

    except Exception as e:
        print(f"❌ Ошибка при инициализации данных: {e}")
        session.rollback()
    finally:
        session.close()


def main():
    """Основная функция приложения"""
    print("=" * 50)
    print("🏢 Система заселения студентов в общежитии")
    print("=" * 50)

    # Создаем тестовые данные если БД пустая
    initialize_test_data()

    # Создаем приложение
    app = QApplication(sys.argv)

    # Настройки шрифта
    font = QFont("Arial", 10)
    app.setFont(font)

    # Создаем и показываем главное меню
    menu_window = MenuWindow()
    menu_window.show()

    # Запускаем цикл событий
    exit_code = app.exec_()

    # Закрываем соединения с БД при выходе
    db_manager.close()

    sys.exit(exit_code)


if __name__ == "__main__":
    # Создаем папку для статических файлов если её нет
    if not os.path.exists("static"):
        os.makedirs("static")

    main()