"""
catalog_page.py — Page Object для страницы каталога https://mangabuff.ru/manga

ВАЖНО: MangaBuff использует библиотеку SlimSelect для кастомных dropdowns.
Нативные <select> скрыты (display:none), взаимодействие через кастомные DOM-элементы.
"""

import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from base_page import BasePage
from manga_page import MangaPage


class CatalogPage(BasePage):

    _PAGE_TITLE = (By.CSS_SELECTOR, "h1.main-title")
    _MANGA_CARDS = (By.CSS_SELECTOR, "a.cards__item")
    _MANGA_CARD_NAME = (By.CSS_SELECTOR, ".cards__name")
    _MANGA_CARD_INFO = (By.CSS_SELECTOR, ".cards__info")
    _FIRST_MANGA_CARD = (By.CSS_SELECTOR, "a.cards__item:first-child")

    _TYPE_FILTER_SELECT = (By.CSS_SELECTOR, "#filter-type_id")
    _GENRE_FILTER_SELECT = (By.CSS_SELECTOR, "#filter-genres")
    _STATUS_FILTER_SELECT = (By.CSS_SELECTOR, "#filter-status_id")

    _APPLY_FILTERS_BUTTON = (By.CSS_SELECTOR, "button.button--primary[type='submit']")
    _RESET_FILTERS_LINK = (By.CSS_SELECTOR, "a.catalog__reset")
    _FILTER_FORM = (By.CSS_SELECTOR, "form#catalog-filter-form")

    _SORT_SELECT = (By.CSS_SELECTOR, "select.sort-select")
    _PAGINATION = (By.CSS_SELECTOR, "ul.pagination")

    _NO_RESULTS_MESSAGE = (By.CSS_SELECTOR, ".cards--empty, .no-results, .catalog__empty")

    _GUEST_PROMO_CLOSE = (By.CSS_SELECTOR, ".guest-reg-promo__close, [data-promo-close]")

    CATALOG_URL = "https://mangabuff.ru/manga"

    def _close_guest_promo_if_present(self):
        try:
            close_btn = WebDriverWait(self.driver, 2, poll_frequency=0.3).until(
                EC.element_to_be_clickable(self._GUEST_PROMO_CLOSE)
            )
            close_btn.click()
            time.sleep(0.3)
        except Exception:
            pass

    def open_catalog(self):

        self.open(self.CATALOG_URL)
        self.wait_for_page_loaded()
        self._close_guest_promo_if_present()
        return self

    def _open_slimselect_dropdown(self, select_locator):

        native_select = self.driver.find_element(*select_locator)
        data_id = native_select.get_attribute("data-id")
        if data_id:
            trigger = self.wait.until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, f"div.ss-main[data-id='{data_id}']")
                )
            )
            trigger.click()
            time.sleep(0.5)

    def _select_slimselect_option(self, select_locator, option_text):

        self._open_slimselect_dropdown(select_locator)
        time.sleep(0.3)

        native_select = self.driver.find_element(*select_locator)
        data_id = native_select.get_attribute("data-id")

        if data_id:
            option_locator = (
                By.XPATH,
                f"//div[@data-id='{data_id}' and contains(@class,'ss-content')]"
                f"//div[@class='ss-option' and normalize-space(text())='{option_text}']"
            )
        else:
            option_locator = (
                By.XPATH,
                f"//div[@class='ss-option' and normalize-space(text())='{option_text}']"
            )

        option = self.wait.until(EC.element_to_be_clickable(option_locator))
        option.click()
        time.sleep(0.3)

        # Закрываем dropdown
        self.driver.find_element(By.TAG_NAME, "body").click()
        time.sleep(0.3)

    def select_type(self, type_name):

        self._close_guest_promo_if_present()
        self.scroll_to_element(self._TYPE_FILTER_SELECT)
        time.sleep(0.3)
        self._select_slimselect_option(self._TYPE_FILTER_SELECT, type_name)

    def select_genre(self, genre_name):

        self._close_guest_promo_if_present()
        self.scroll_to_element(self._GENRE_FILTER_SELECT)
        time.sleep(0.3)
        self._select_slimselect_option(self._GENRE_FILTER_SELECT, genre_name)

    def select_status(self, status_name):

        self._close_guest_promo_if_present()
        self.scroll_to_element(self._STATUS_FILTER_SELECT)
        time.sleep(0.3)
        self._select_slimselect_option(self._STATUS_FILTER_SELECT, status_name)

    def apply_filters(self):

        self._close_guest_promo_if_present()
        self.scroll_to_element(self._APPLY_FILTERS_BUTTON)
        time.sleep(0.3)
        self.click(self._APPLY_FILTERS_BUTTON)
        self.wait_for_page_loaded()
        self._close_guest_promo_if_present()
        time.sleep(1)

    def reset_filters(self):

        self._close_guest_promo_if_present()
        self.scroll_to_element(self._RESET_FILTERS_LINK)
        time.sleep(0.3)
        self.click(self._RESET_FILTERS_LINK)
        self.wait_for_page_loaded()
        self._close_guest_promo_if_present()
        time.sleep(1)

    def get_manga_cards_count(self):

        try:
            cards = WebDriverWait(self.driver, 10, poll_frequency=0.5).until(
                lambda d: d.find_elements(*self._MANGA_CARDS)
            )
            return len(cards)
        except TimeoutException:
            return 0

    def get_first_manga_title(self):

        card_name = self.wait_for_element_visible(self._MANGA_CARD_NAME)
        return card_name.text.strip()

    def get_all_manga_titles(self):

        elements = self.find_elements(self._MANGA_CARD_NAME)
        return [el.text.strip() for el in elements]

    def get_all_manga_info(self):

        elements = self.find_elements(self._MANGA_CARD_INFO)
        return [el.text.strip() for el in elements]

    def click_first_manga(self):

        self._close_guest_promo_if_present()
        self.scroll_to_element(self._FIRST_MANGA_CARD)
        time.sleep(0.3)
        self.click(self._FIRST_MANGA_CARD)
        self.wait_for_page_loaded()
        self._close_guest_promo_if_present()
        return MangaPage(self.driver)

    def is_no_results_displayed(self):

        if self.is_element_present(self._NO_RESULTS_MESSAGE, timeout=3):
            return True
        try:
            cards = self.driver.find_elements(*self._MANGA_CARDS)
            if len(cards) == 0:
                return True
        except Exception:
            pass
        return False

    def is_catalog_loaded(self):

        return self.is_element_visible(self._PAGE_TITLE, timeout=10)

    def get_page_title_text(self):

        return self.find_element(self._PAGE_TITLE).text.strip()

    def is_pagination_present(self):

        return self.is_element_present(self._PAGINATION, timeout=5)

    def get_current_url(self):
        return self.driver.current_url