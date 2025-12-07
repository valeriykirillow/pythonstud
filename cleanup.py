"""
Очистка лишних файлов БД
"""
import os
import glob


def cleanup_databases():
    """Удалить все файлы БД кроме одного"""
    print("🧹 Очистка лишних файлов БД")
    print("=" * 50)

    # Находим все файлы .db
    db_files = []
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith('.db'):
                full_path = os.path.join(root, file)
                db_files.append(full_path)

    if not db_files:
        print("Файлы БД не найдены")
        return

    print(f"Найдено файлов БД: {len(db_files)}")
    for i, db_file in enumerate(db_files, 1):
        size = os.path.getsize(db_file)
        print(f"{i}. {db_file} ({size} байт)")

    # Оставляем самый новый файл
    if db_files:
        # Сортируем по времени изменения (новые первыми)
        db_files.sort(key=os.path.getmtime, reverse=True)

        keep_file = db_files[0]  # Самый новый файл
        delete_files = db_files[1:]  # Все остальные

        print(f"\n✅ Оставляем файл: {keep_file}")

        if delete_files:
            print("\n🗑️ Удаляем следующие файлы:")
            for db_file in delete_files:
                try:
                    os.remove(db_file)
                    print(f"  ✓ Удалено: {db_file}")
                except Exception as e:
                    print(f"  ✗ Ошибка удаления {db_file}: {e}")

        # Переименовываем оставшийся файл в dormitory.db в корне проекта
        target_path = "dormitory.db"
        if keep_file != target_path:
            try:
                if os.path.exists(target_path):
                    backup_path = target_path + ".backup"
                    os.rename(target_path, backup_path)
                    print(f"  💾 Создана резервная копия: {backup_path}")

                os.rename(keep_file, target_path)
                print(f"  🔄 Переименован в: {target_path}")
            except Exception as e:
                print(f"  ✗ Ошибка переименования: {e}")


def create_correct_structure():
    """Создание правильной структуры проекта"""
    print("\n📁 Создание структуры проекта")
    print("=" * 50)

    # Папки которые должны быть
    required_dirs = [
        "controllers",
        "static"
    ]

    for dir_name in required_dirs:
        if not os.path.exists(dir_name):
            os.makedirs(dir_name)
            print(f"✅ Создана папка: {dir_name}")
        else:
            print(f"✓ Папка существует: {dir_name}")

    # Файлы которые должны быть в корне
    required_files_root = [
        "main.py",
        "models.py",
        "database.py",
        "dao.py",
        "requirements.txt"
    ]

    print("\n📄 Файлы в корне проекта:")
    for file_name in required_files_root:
        if os.path.exists(file_name):
            print(f"  ✓ {file_name}")
        else:
            print(f"  ✗ {file_name} - ОТСУТСТВУЕТ!")


if __name__ == "__main__":
    cleanup_databases()
    create_correct_structure()

    print("\n" + "=" * 50)
    print("✅ Очистка завершена!")
    print("Теперь в проекте должен быть ТОЛЬКО ОДИН файл dormitory.db")
    print("в корневой папке проекта.")