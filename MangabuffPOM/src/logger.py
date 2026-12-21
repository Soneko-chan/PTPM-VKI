import logging
import os
import sys

# Шаблон строки лога (аналог template в Serilog)
# Содержит: время, уровень (до 7 символов для выравнивания), имя логгера и сообщение
log_format = "%(asctime)s | [%(levelname)-7s] | %(name)s | %(message)s"
date_format = "%Y-%m-%d %H:%M:%S"

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")

os.makedirs(LOG_DIR, exist_ok=True)

# Базовая настройка корневого логгера
logging.basicConfig(
    level=logging.DEBUG,  # Минимальный уровень логирования (аналог MinimumLevel.Debug)
    format=log_format,
    datefmt=date_format,
    handlers=[
        logging.StreamHandler(sys.stdout),                         # Настройка логирования в консоль
        logging.FileHandler(LOG_FILE, encoding="utf-8", mode="w"), # Настройка логирования в файл
    ]
)

logging.info("Логгер успешно сконфигурирован")


def setup_logging(level=logging.INFO):
    """Настраивает уровень логирования проекта и возвращает корневой логгер."""
    logger = logging.getLogger("mangabuff")
    logger.setLevel(level)
    return logger


def get_logger(name):
    """Возвращает дочерний логгер проекта (например, get_logger('CatalogPage'))."""
    if not name.startswith("mangabuff"):
        name = "mangabuff." + name
    return logging.getLogger(name)
