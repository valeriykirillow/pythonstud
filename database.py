"""
Управление базой данных
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from models import Base


class DatabaseManager:
    """Менеджер базы данных"""

    # АБСОЛЮТНЫЙ путь к файлу БД (в папке проекта)
    @staticmethod
    def get_db_path():
        """Получить абсолютный путь к файлу БД"""
        # Путь относительно этого файла (database.py)
        base_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(base_dir)  # Поднимаемся на уровень выше (из controllers в проект)
        return os.path.join(project_root, "dormitory.db")

    DB_PATH = get_db_path()
    DB_URL = f"sqlite:///{DB_PATH}"

    # Singleton
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self._engine = None
            self._Session = None
            self._init_database()
            self._initialized = True

    def _init_database(self):
        """Инициализация базы данных"""
        print(f"📁 База данных: {self.DB_PATH}")
        print(f"📁 Существует: {os.path.exists(self.DB_PATH)}")

        # Создаем директорию если её нет
        db_dir = os.path.dirname(self.DB_PATH)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
            print(f"📁 Создана директория: {db_dir}")

        # Создаем движок БД
        self._engine = create_engine(
            self.DB_URL,
            echo=False,
            connect_args={"check_same_thread": False}
        )

        # Создаем таблицы если их нет
        Base.metadata.create_all(self._engine)

        # Создаем фабрику сессий
        self._Session = sessionmaker(
            bind=self._engine,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False
        )

        print("✅ База данных инициализирована")

    def get_session(self) -> Session:
        """Получить новую сессию"""
        if self._Session is None:
            self._init_database()
        return self._Session()

    def close(self):
        """Закрыть все соединения"""
        if self._engine:
            self._engine.dispose()
            print("✅ Соединения с БД закрыты")


# Глобальный экземпляр менеджера БД
db_manager = DatabaseManager()