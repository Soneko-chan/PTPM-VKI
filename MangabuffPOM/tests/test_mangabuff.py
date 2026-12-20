import unittest
import sys
import time
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

from src.logger import get_logger, setup_logging

# ИСПРАВЛЕННЫЕ ИМПОРТЫ:
from src.main_page import MainPage
from src.catalog_page import CatalogPage
from src.manga_page import MangaPage

setup_logging()
log = get_logger("tests")


class TestMangaBuff(unittest.TestCase):

    BASE_URL = "https://mangabuff.ru/"
    CATALOG_URL = "https://mangabuff.ru/manga"

    def setUp(self):

        log.info("=" * 90)
        log.info("СТАРТ ТЕСТА: %s", self._testMethodName)
        log.info("=" * 90)

        chrome_options = Options()
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option("useAutomationExtension", False)
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )

        try:
            self.driver = webdriver.Chrome(options=chrome_options)
        except Exception:
            log.exception(
                "Не удалось запустить Chrome WebDriver. "
                "Проверьте, что установлен chromedriver и доступен Selenium Manager."
            )
            raise

        log.info(
            "Chrome запущен: версия %s, драйвер %s",
            self.driver.capabilities.get("browserVersion"),
            self.driver.capabilities.get("chrome", {}).get("chromedriverVersion", "н/д"),
        )

        # Удаление navigator.webdriver
        self.driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    window.navigator.chrome = {runtime: {}};
                """
            },
        )

        self.driver.implicitly_wait(5)

        # Page Objects
        self.main_page = MainPage(self.driver)
        self.catalog_page = CatalogPage(self.driver)
        self.manga_page = MangaPage(self.driver)

    def tearDown(self):

        log.info("Окончание теста: %s", self._testMethodName)
        if self.driver:
            self.driver.quit()

    # ==================== ТЕСТЫ ====================

    def test_search_existing_manga(self):

        search_query = "Берсерк"

        self.main_page.open_main()
        time.sleep(2)

        results_page = self.main_page.search_manga(search_query)
        time.sleep(2)

        cards_count = results_page.get_manga_cards_count()
        self.assertGreater(cards_count, 0,
            f"Ожидалось найти результаты по запросу '{search_query}', но карточек: {cards_count}")

        log.info("[OK] Поиск %r: найдено %d результатов", search_query, cards_count)

    def test_search_nonexistent_manga(self):

        search_query = "qwrtpzxc918273"

        self.main_page.open_main()
        time.sleep(2)

        results_page = self.main_page.search_manga(search_query)
        time.sleep(2)

        cards_count = results_page.get_manga_cards_count()
        no_results = results_page.is_no_results_displayed()

        self.assertTrue(cards_count == 0 or no_results,
            f"Ожидалось отсутствие результатов для '{search_query}', "
            f"но найдено карточек: {cards_count}")

        log.info("[OK] Поиск несуществующей манги: результатов = %d", cards_count)

    def test_filter_by_type(self):

        filter_type = "Манхва"

        self.catalog_page.open_catalog()
        time.sleep(2)

        self.catalog_page.select_type(filter_type)
        time.sleep(0.5)
        self.catalog_page.apply_filters()
        time.sleep(2)

        filtered_count = self.catalog_page.get_manga_cards_count()
        self.assertGreater(filtered_count, 0,
            f"После фильтрации по типу '{filter_type}' ожидалось наличие результатов")

        manga_info_list = self.catalog_page.get_all_manga_info()
        manhwa_count = sum(1 for info in manga_info_list if "Манхва" in info)
        self.assertGreater(manhwa_count, 0,
            f"Ожидалось, что результаты содержат 'Манхва'. Первые 3: {manga_info_list[:3]}")

        log.info("[OK] Фильтр по типу %r: карточек = %d, манхв = %d",
                 filter_type, filtered_count, manhwa_count)

    def test_filter_by_genre(self):

        genre_name = "Экшен"

        self.catalog_page.open_catalog()
        time.sleep(2)

        self.catalog_page.select_genre(genre_name)
        time.sleep(0.5)
        self.catalog_page.apply_filters()
        time.sleep(2)

        filtered_count = self.catalog_page.get_manga_cards_count()
        self.assertGreater(filtered_count, 0,
            f"После фильтрации по жанру '{genre_name}' ожидалось наличие результатов")

        log.info("[OK] Фильтр по жанру %r: найдено %d результатов", genre_name, filtered_count)

    def test_reset_filters(self):

        self.catalog_page.open_catalog()
        time.sleep(2)

        initial_count = self.catalog_page.get_manga_cards_count()

        self.catalog_page.select_type("Маньхуа")
        time.sleep(0.5)
        self.catalog_page.apply_filters()
        time.sleep(2)

        filtered_count = self.catalog_page.get_manga_cards_count()

        self.catalog_page.reset_filters()
        time.sleep(2)

        reset_count = self.catalog_page.get_manga_cards_count()
        self.assertGreater(reset_count, 0,
            "После сброса фильтров каталог не должен быть пустым")

        current_url = self.catalog_page.get_current_url()
        self.assertTrue(
            current_url.rstrip("/").endswith("/manga") or "type_id" not in current_url,
            f"URL не должен содержать параметры фильтров. URL: {current_url}")

        log.info("[OK] Сброс фильтров: %d -> %d -> %d", initial_count, filtered_count, reset_count)

    def test_empty_filter_combination(self):

        self.catalog_page.open_catalog()
        time.sleep(2)

        chapters_from = self.catalog_page.wait_for_element(
            (By.CSS_SELECTOR, "input[name='chapters_from']")
        )
        chapters_from.clear()
        chapters_from.send_keys("9999")

        chapters_to = self.catalog_page.wait_for_element(
            (By.CSS_SELECTOR, "input[name='chapters_to']")
        )
        chapters_to.clear()
        chapters_to.send_keys("10000")

        time.sleep(0.5)
        self.catalog_page.apply_filters()
        time.sleep(2)

        cards_count = self.catalog_page.get_manga_cards_count()
        no_results = self.catalog_page.is_no_results_displayed()

        self.assertTrue(cards_count == 0 or no_results,
            f"Ожидалось 0 результатов, но найдено: {cards_count}")

        log.info("[OK] Противоречивые фильтры: карточек = %d", cards_count)

    def test_open_manga_page(self):

        self.catalog_page.open_catalog()
        time.sleep(2)

        first_manga_title = self.catalog_page.get_first_manga_title()
        self.assertTrue(len(first_manga_title) > 0,
            "Название первой манги не должно быть пустым")

        manga_page = self.catalog_page.click_first_manga()
        time.sleep(2)

        is_loaded = manga_page.is_page_loaded()
        self.assertTrue(is_loaded, "Страница манги должна быть загружена")

        page_title = manga_page.get_title()
        self.assertTrue(len(page_title) > 0, "Заголовок манги не должен быть пустым")

        current_url = manga_page.get_current_url()
        self.assertIn("/manga/", current_url,
            f"URL должен содержать '/manga/'. URL: {current_url}")

        chapters_count = manga_page.get_chapters_count()
        self.assertGreaterEqual(chapters_count, 0,
            "Количество глав должно быть >= 0")

        log.info("[OK] Страница манги: %r, глав: %d", page_title, chapters_count)


if __name__ == "__main__":
    unittest.main(verbosity=2)