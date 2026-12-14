py -3.11 run_tests.py"""
logger.py — единая настройка логирования для проекта Mangabuff POM.

Логи пишутся одновременно:
  * в консоль (stdout), чтобы PowerShell не подсвечивал их как ошибки;
  * в файл logs/test_run.log в кодировке UTF-8.
"""

import logging
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")

_LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)-35s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(level=logging.INFO):
    """Настраивает логирование один раз за запуск и возвращает корневой логгер проекта."""

    logger = logging.getLogger("mangabuff")
    if logger.handlers:
        return logger

    logger.setLevel(level)
    logger.propagate = False

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    # Консоль: пишем в stdout, а не в stderr — иначе PowerShell показывает
    # каждую строку как NativeCommandError, хотя тесты проходят.
    console_handler = logging.StreamHandler(stream=sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    os.makedirs(LOG_DIR, exist_ok=True)
    file_handler = logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8")
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


def get_logger(name):
    """Возвращает дочерний логгер проекта (например, get_logger('catalog_page'))."""

    if not name.startswith("mangabuff"):
        name = "mangabuff." + name
    return logging.getLogger(name)
