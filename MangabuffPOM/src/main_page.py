"""
main_page.py — Page Object для главной страницы https://mangabuff.ru/
"""

import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from .base_page import BasePage
from .catalog_page import CatalogPage


class MainPage(BasePage):

    _CATALOG_LINK = (By.CSS_SELECTOR, "a[href*='/manga']")
    _HEADER_SEARCH_TRIGGER = (By.CSS_SELECTOR, "a.header-search, [data-modal-trigger='modal-search']")
    _SEARCH_INPUT = (By.CSS_SELECTOR, "input[name='q'], .search-bar__input")
    _SEARCH_FORM = (By.CSS_SELECTOR, "form.search-bar__container, form.search-form, .header-search form")
    _MAIN_CONTENT = (By.CSS_SELECTOR, ".main, .wrapper, main")
    _SITE_LOGO = (By.CSS_SELECTOR, ".logo, .header__logo, a[href='https://mangabuff.ru/']")
    _SEARCH_RESULTS = (By.CSS_SELECTOR, ".search-results, .search-dropdown, .autocomplete-results")
    _GUEST_PROMO_CLOSE = (By.CSS_SELECTOR, ".guest-reg-promo__close, [data-promo-close]")

    BASE_URL = "https://mangabuff.ru/"
    CATALOG_URL = "https://mangabuff.ru/manga"


    def open_main(self):
        self.log.info("Открываю главную страницу Mangabuff")
        self.open(self.BASE_URL)
        self.wait_for_page_loaded()
        self._close_guest_promo_if_present()
        return self

    def _close_guest_promo_if_present(self):
        try:
            close_btn = WebDriverWait(self.driver, 3, poll_frequency=0.3).until(
                EC.element_to_be_clickable(self._GUEST_PROMO_CLOSE)
            )
            close_btn.click()
            self.log.info("Закрыл гостевой промо-баннер")
            time.sleep(0.5)
        except Exception:
            self.log.debug("Гостевой промо-баннер не найден — пропускаю")

    def open_catalog(self):
        self.log.info("Открываю каталог манги")
        self.open(self.CATALOG_URL)
        self.wait_for_page_loaded()
        self._close_guest_promo_if_present()
        return CatalogPage(self.driver)

    def open_search(self):
        """Открывает модальное окно поиска (по умолчанию оно скрыто)."""
        self.log.info("Открываю модальное окно поиска")
        self._close_guest_promo_if_present()
        self.click(self._HEADER_SEARCH_TRIGGER)
        return self

    def get_search_input(self):
        return self.find_element(self._SEARCH_INPUT)

    def search_manga(self, query):

        # Поле поиска находится в модальном окне, поэтому сначала открываем его.
        self.log.info("Поиск манги по запросу: %r", query)
        self.open_search()
        search_input = self.wait_for_element_visible(self._SEARCH_INPUT)
        search_input.clear()
        search_input.send_keys(query)
        self.log.debug("Запрос введён, отправляю форму клавишей Enter")
        time.sleep(0.3)
        search_input.send_keys(Keys.ENTER)
        time.sleep(1)
        self.wait_for_page_loaded()
        self.wait_for_url_contains("/search")
        self._close_guest_promo_if_present()
        self.log.info("Поиск выполнен, текущий URL: %s", self.get_current_url())
        return CatalogPage(self.driver)

    def is_main_page_loaded(self):
        return self.is_element_visible(self._MAIN_CONTENT, timeout=10)

    def is_search_input_visible(self):
        return self.is_element_visible(self._SEARCH_INPUT, timeout=5)