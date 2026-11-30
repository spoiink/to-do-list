import os

from dotenv import load_dotenv

load_dotenv()  # читает файл .env и кладёт значения в переменные окружения

DATABASE_URL = os.environ["DATABASE_URL"]
SECRET_KEY = os.environ["SECRET_KEY"]
MEDIA_SERVICE_URL = os.environ["MEDIA_SERVICE_URL"]  # куда слать запросы
MEDIA_API_KEY = os.environ["MEDIA_API_KEY"]  # пропуск в media_service
