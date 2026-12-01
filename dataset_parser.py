import os
import time
from urllib.parse import quote
import requests
from selenium import webdriver

# Категории изображений
CATEGORIES = {
    "octopuses": "осьминог",
    "seahorse": "морской конёк",
    "seastar": "морская звезда",
    "shark": "акула",
    "squid": "кальмар",
    "turtles": "морская черепаха"
}

COUNT = 100
FOLDER = "sea"

os.makedirs(FOLDER, exist_ok=True)

driver = webdriver.Chrome()

# Функция скачивания изображений
def download_with_requests(url, user_agent, cookies):
    headers = {
        "User-Agent": user_agent
    }

    response = requests.get(
        url,
        headers=headers,
        cookies=cookies,
        timeout=15
    )

    return response.status_code, response.content


# Перебираем все категории
for category, query in CATEGORIES.items():

    print("\nКатегория:", query)

    # Создаём отдельную папку для категории
    folder = os.path.join(FOLDER, category)
    os.makedirs(folder, exist_ok=True)

    # Открываем Яндекс.Картинки
    driver.get(
        "https://yandex.ru/images/search?text=" + quote(query)
    )

    time.sleep(3)

    # Прокручиваем страницу
    for _ in range(10):
        driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight);"
        )
        time.sleep(2)

    # Получаем User-Agent
    user_agent = driver.execute_script(
        "return navigator.userAgent;"
    )

    # Получаем Cookies
    cookies = {}

    for c in driver.get_cookies():
        cookies[c["name"]] = c["value"]

    # Получаем ссылки на изображения
    all_srcs = driver.execute_script(
        "return Array.from(document.images)"
        ".map(img => img.src || img.dataset.src);"
    )

    links = []

    for src in all_srcs:
        if src and "avatars.mds.yandex.net" in src:

            if src.startswith("//"):
                src = "https:" + src

            if src not in links:
                links.append(src)

    print("Найдено ссылок:", len(links))

    saved = 0

    # Скачиваем изображения
    for link in links:

        if saved >= COUNT:
            break

        try:
            code, data = download_with_requests(
                link, user_agent, cookies
            )

        except requests.RequestException as error:
            print("Ошибка:", error)
            continue

        if code == 200:

            path = os.path.join(
                folder, f"{category}_{saved + 1}.jpg"
            )

            with open(path, "wb") as file:
                file.write(data)

            saved += 1

            print(f"[{saved}/{COUNT}] Скачано:", path)

    print("Всего скачано для категории:", saved)

driver.quit()

print("\nСбор изображений завершён!")