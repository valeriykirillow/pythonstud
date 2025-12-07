"""
Модели данных для приложения
"""
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from typing import Optional

Base = declarative_base()


class Room(Base):
    """Модель комнаты"""
    __tablename__ = 'rooms'

    number = Column(Integer, primary_key=True)
    capacity = Column(Integer, nullable=False)
    students = relationship("Student", back_populates="room", cascade="all, delete-orphan")

    def __init__(self, number: int, capacity: int):
        self.number = number
        self.capacity = capacity

    def add_student(self, student: 'Student') -> bool:
        """Добавляет студента в комнату"""
        if self.capacity > 0:
            student.room = self
            self.capacity -= 1
            return True
        return False

    def __str__(self) -> str:
        return str(self.number)

    def __repr__(self) -> str:
        return f"Room({self.number}, {self.capacity})"


class Student(Base):
    """Модель студента"""
    __tablename__ = 'students'

    id = Column(Integer, primary_key=True, autoincrement=True)
    surname = Column(String(100), nullable=False)
    name = Column(String(100), nullable=False)
    patronymic = Column(String(100))
    gender = Column(String(10))
    course = Column(Integer)
    group = Column('student_group', Integer)
    room_number = Column(Integer, ForeignKey('rooms.number'))

    room = relationship("Room", back_populates="students")

    def __init__(self, surname: str, name: str, patronymic: str,
                 gender: str, course: int, group: int, room: Optional[Room] = None):
        self.surname = surname
        self.name = name
        self.patronymic = patronymic
        self.gender = gender
        self.course = course
        self.group = group
        self.room = room

    def __repr__(self) -> str:
        return f"Student({self.surname} {self.name})"