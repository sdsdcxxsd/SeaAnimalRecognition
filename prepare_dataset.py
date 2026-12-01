import os
import hashlib
import shutil
from PIL import Image

FOLDER = "sea"
OUTPUT = "sea_clean"

total = 0
hashes = set()

# Перебираем категории животных
for category in os.listdir(FOLDER):

    folder = os.path.join(FOLDER, category)

    if not os.path.isdir(folder):
        continue

    output_folder = os.path.join(OUTPUT, category)
    os.makedirs(output_folder, exist_ok=True)

    saved = 0
    skipped = 0

    # Проверяем каждое изображение
    for filename in os.listdir(folder):

        path = os.path.join(folder, filename)

        try:
            with Image.open(path) as img:

                # Преобразуем изображение в RGB
                img = img.convert("RGB")

                # Проверяем на одинаковые изображения
                image_hash = hashlib.sha256(
                    str(img.size).encode() + img.tobytes()
                ).hexdigest()

                if image_hash in hashes:
                    skipped += 1
                    continue

                # Сохраняем в настоящем формате JPEG
                output_path = os.path.join(
                    output_folder, f"{category}_{saved + 1}.jpg"
                )

                img.save(output_path, "JPEG")

                hashes.add(image_hash)
                saved += 1

        except Exception as error:
            skipped += 1
            print("Ошибка файла:", filename, error)

    total += saved

    print(f"{category}:")
    print("  Готовых изображений:", saved)
    print("  Пропущено:", skipped)

# Создаём ZIP-архив
shutil.make_archive("sea", "zip", OUTPUT)

print("\nВсего готовых изображений:", total)
print("Архив sea.zip успешно создан!")