"""
Data Access Object (DAO) для работы с базой данных
"""
from typing import List, Optional
from models import Room, Student
from database import db_manager


class RoomDAO:
    """DAO для работы с комнатами"""

    @staticmethod
    def get_all() -> List[Room]:
        """Получить все комнаты"""
        session = db_manager.get_session()
        try:
            rooms = session.query(Room).order_by(Room.number).all()
            # Предзагружаем студентов для каждой комнаты
            for room in rooms:
                # Ленивая загрузка - просто обращаемся к свойству
                _ = room.students
            return rooms
        except Exception as e:
            print(f"❌ Ошибка при получении комнат: {e}")
            return []
        finally:
            session.close()

    @staticmethod
    def get_by_number(number: int) -> Optional[Room]:
        """Получить комнату по номеру"""
        session = db_manager.get_session()
        try:
            room = session.query(Room).filter(Room.number == number).first()
            if room:
                _ = room.students  # Предзагрузка студентов
            return room
        except Exception as e:
            print(f"❌ Ошибка при получении комнаты: {e}")
            return None
        finally:
            session.close()

    @staticmethod
    def save(room: Room) -> bool:
        """Сохранить комнату"""
        session = db_manager.get_session()
        try:
            session.add(room)
            session.commit()
            print(f"✅ Комната {room.number} сохранена")
            return True
        except Exception as e:
            session.rollback()
            print(f"❌ Ошибка сохранения комнаты: {e}")
            return False
        finally:
            session.close()

    @staticmethod
    def delete(number: int) -> bool:
        """Удалить комнату"""
        session = db_manager.get_session()
        try:
            room = session.query(Room).filter(Room.number == number).first()
            if room:
                # Удаляем связь у студентов
                for student in room.students:
                    student.room = None
                    session.merge(student)

                session.delete(room)
                session.commit()
                print(f"✅ Комната {number} удалена")
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"❌ Ошибка удаления комнаты: {e}")
            return False
        finally:
            session.close()


class StudentDAO:
    """DAO для работы со студентами"""

    @staticmethod
    def get_all() -> List[Student]:
        """Получить всех студентов"""
        session = db_manager.get_session()
        try:
            students = session.query(Student).order_by(Student.id).all()
            # Предзагружаем комнаты для каждого студента
            for student in students:
                _ = student.room  # Ленивая загрузка комнаты
            return students
        except Exception as e:
            print(f"❌ Ошибка при получении студентов: {e}")
            return []
        finally:
            session.close()

    @staticmethod
    def get_by_id(student_id: int) -> Optional[Student]:
        """Получить студента по ID"""
        session = db_manager.get_session()
        try:
            student = session.query(Student).filter(Student.id == student_id).first()
            if student:
                _ = student.room  # Предзагрузка комнаты
            return student
        except Exception as e:
            print(f"❌ Ошибка при получении студента: {e}")
            return None
        finally:
            session.close()

    @staticmethod
    def save(student: Student) -> bool:
        """Сохранить студента"""
        session = db_manager.get_session()
        try:
            session.add(student)
            session.commit()
            print(f"✅ Студент {student.name} сохранен")
            return True
        except Exception as e:
            session.rollback()
            print(f"❌ Ошибка сохранения студента: {e}")
            return False
        finally:
            session.close()

    @staticmethod
    def update(student: Student) -> bool:
        """Обновить студента"""
        session = db_manager.get_session()
        try:
            session.merge(student)
            session.commit()
            print(f"✅ Студент {student.id} обновлен")
            return True
        except Exception as e:
            session.rollback()
            print(f"❌ Ошибка обновления студента: {e}")
            return False
        finally:
            session.close()

    @staticmethod
    def delete(student_id: int) -> bool:
        """Удалить студента"""
        session = db_manager.get_session()
        try:
            student = session.query(Student).filter(Student.id == student_id).first()
            if student:
                # Освобождаем место в комнате
                if student.room:
                    student.room.capacity += 1
                    session.merge(student.room)

                session.delete(student)
                session.commit()
                print(f"✅ Студент {student_id} удален")
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"❌ Ошибка удаления студента: {e}")
            return False
        finally:
            session.close()

    @staticmethod
    def exists(surname: str, name: str) -> bool:
        """Проверить существование студента"""
        session = db_manager.get_session()
        try:
            count = session.query(Student).filter(
                Student.surname.ilike(surname),
                Student.name.ilike(name)
            ).count()
            return count > 0
        except Exception as e:
            print(f"❌ Ошибка проверки студента: {e}")
            return False
        finally:
            session.close()