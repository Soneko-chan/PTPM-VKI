"""
run_tests.py — запуск всех тестов проекта с логированием.

Особенности:
  * весь вывод (включая отчёт unittest) идёт в stdout — поэтому PowerShell
    больше не показывает прошедшие тесты как NativeCommandError;
  * все шаги пишутся в консоль и в файл logs/test_run.log (UTF-8);
  * код возврата 0 при успешном прогоне и 1 при падениях/ошибках.

Запуск:
    py -3.11 run_tests.py
"""

import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.logger import LOG_FILE, get_logger, setup_logging


def main():
    os.chdir(PROJECT_ROOT)

    setup_logging()
    log = get_logger("runner")

    log.info("Запуск тестов Mangabuff POM")
    log.info("Python: %s", sys.version.split()[0])
    log.info("Рабочая папка: %s", PROJECT_ROOT)
    try:
        import selenium
        log.info("Selenium: %s", selenium.__version__)
    except Exception as exc:  # pragma: no cover - зависит от окружения
        log.error("Selenium не установлен: %s", exc)

    loader = unittest.TestLoader()
    selected = sys.argv[1:]
    if selected:
        log.info("Запуск выбранных тестов: %s", ", ".join(selected))
        suite = loader.loadTestsFromNames(selected)
    else:
        suite = loader.discover(start_dir="tests", pattern="test_*.py", top_level_dir=PROJECT_ROOT)

    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2, buffer=False)
    result = runner.run(suite)

    failed = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)
    passed = result.testsRun - failed - errors - skipped

    log.info("=" * 90)
    log.info(
        "ИТОГ: всего=%d, успешно=%d, падений=%d, ошибок=%d, пропущено=%d",
        result.testsRun, passed, failed, errors, skipped,
    )
    log.info("Лог сохранён в файл: %s", LOG_FILE)
    log.info("=" * 90)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
