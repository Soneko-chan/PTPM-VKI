
import time
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from .base_page import BasePage


class MangaPage(BasePage):

    _MANGA_TITLE = (By.CSS_SELECTOR, "h1.manga__name, h1.manga__title, h1.page__title, h1.manga-header__title, .manga h1, h1")
    _MANGA_DESCRIPTION = (By.CSS_SELECTOR, ".manga__description, .manga-desc, .manga__desc, .page__description, [class*='description']")
    _MANGA_INFO = (By.CSS_SELECTOR, ".manga__info, .manga-info, .manga-header__info")
    _MANGA_TYPE = (By.CSS_SELECTOR, ".manga__type, .manga-type, .manga__middle-link")
    _MANGA_GENRES = (By.CSS_SELECTOR, ".manga__genres, .manga-genres, .genres-list, .tags")
    _CHAPTERS_LIST = (By.CSS_SELECTOR, ".chapters-list, .manga-chapters, .chapters, .chapters__list, [class*='chapter-list']")
    _CHAPTER_ITEM = (By.CSS_SELECTOR, ".chapters-list a, .chapters__item, .chapter-item, .chapters a[href*='/'], .hot-chapters__item")
    _CHAPTERS_COUNT = (By.CSS_SELECTOR, ".chapters-count, .chapters__count")
    _CHAPTERS_TAB = (By.CSS_SELECTOR, ".tabs__item[data-page='chapters']")
    _READ_BUTTON = (By.CSS_SELECTOR, "a.read-btn, .manga__read, button.read-button, a[href*='/1/1'], .manga-actions__read")
    _MANGA_POSTER = (By.CSS_SELECTOR, ".manga__poster, .manga-poster, .manga-header__poster img")
    _MANGA_RATING = (By.CSS_SELECTOR, ".manga__rating, .manga-rating, .rating__value")
    _MANGA_PAGE_CONTAINER = (By.CSS_SELECTOR, ".manga, .manga-page, .page--manga, .main--manga, main .container")
    _GUEST_PROMO_CLOSE = (By.CSS_SELECTOR, ".guest-reg-promo__close, [data-promo-close]")



    def _close_guest_promo_if_present(self):
        try:
            close_btn = WebDriverWait(self.driver, 2, poll_frequency=0.3).until(
                EC.element_to_be_clickable(self._GUEST_PROMO_CLOSE)
            )
            close_btn.click()
            time.sleep(0.3)
        except Exception:
            pass

    def get_title(self):

        self._close_guest_promo_if_present()
        title_element = self.wait_for_element_visible(self._MANGA_TITLE, timeout=10)
        return title_element.text.strip()

    def get_description(self):

        try:
            desc_element = self.wait_for_element_visible(self._MANGA_DESCRIPTION, timeout=5)
            return desc_element.text.strip()
        except TimeoutException:
            return ""

    def get_chapters_count(self):

        # На странице манги общее число глав написано в заголовке вкладки: "Главы (430)".
        try:
            tab = self.driver.find_element(*self._CHAPTERS_TAB)
            numbers = re.findall(r'\d+', tab.text)
            if numbers:
                return int(numbers[0])
        except Exception:
            pass

        try:
            count_element = self.driver.find_element(*self._CHAPTERS_COUNT)
            numbers = re.findall(r'\d+', count_element.text.strip())
            if numbers:
                return int(numbers[0])
        except Exception:
            pass

        try:
            chapters = self.driver.find_elements(*self._CHAPTER_ITEM)
            return len(chapters)
        except Exception:
            return 0

    def is_page_loaded(self):

        try:
            title_visible = self.is_element_visible(self._MANGA_TITLE, timeout=10)
            url_contains_manga = "/manga/" in self.driver.current_url
            return title_visible and url_contains_manga
        except Exception:
            return False

    def get_manga_type(self):

        try:
            type_element = self.wait_for_element_visible(self._MANGA_TYPE, timeout=5)
            return type_element.text.strip()
        except TimeoutException:
            return ""

    def get_genres(self):

        try:
            genres_element = self.wait_for_element_visible(self._MANGA_GENRES, timeout=5)
            links = genres_element.find_elements(By.TAG_NAME, "a")
            if links:
                return [link.text.strip() for link in links if link.text.strip()]
            return [genres_element.text.strip()]
        except TimeoutException:
            return []

    def get_rating(self):

        try:
            rating_element = self.wait_for_element_visible(self._MANGA_RATING, timeout=5)
            return rating_element.text.strip()
        except TimeoutException:
            return ""

    def is_read_button_present(self):

        return self.is_element_present(self._READ_BUTTON, timeout=5)

    def click_read_button(self):

        self._close_guest_promo_if_present()
        self.click(self._READ_BUTTON)
        self.wait_for_page_loaded()

    def is_poster_visible(self):

        return self.is_element_visible(self._MANGA_POSTER, timeout=5)

    def get_full_info(self):

        return {
            "title": self.get_title(),
            "description": self.get_description(),
            "type": self.get_manga_type(),
            "genres": self.get_genres(),
            "rating": self.get_rating(),
            "chapters_count": self.get_chapters_count(),
        }