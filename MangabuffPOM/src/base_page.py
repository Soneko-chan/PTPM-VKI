from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from .logger import get_logger


class BasePage:

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10, poll_frequency=0.5)
        self.short_wait = WebDriverWait(driver, 5, poll_frequency=0.3)
        self.log = get_logger(self.__class__.__name__)

    def find_element(self, locator):
        self.log.debug("Ищу элемент: %s", locator)
        try:
            return self.wait.until(EC.presence_of_element_located(locator))
        except TimeoutException:
            self.log.error("Элемент не найден за 10 с: %s", locator)
            raise

    def find_elements(self, locator):

        self.log.debug("Ищу элементы: %s", locator)
        self.wait.until(EC.presence_of_element_located(locator))
        return self.driver.find_elements(*locator)

    def click(self, locator):

        self.log.info("Клик по элементу: %s", locator)
        try:
            element = self.wait.until(EC.element_to_be_clickable(locator))
            element.click()
        except Exception as exc:
            self.log.error("Не удалось кликнуть по %s: %s", locator, exc)
            raise

    def send_keys(self, locator, text):

        self.log.info("Ввод текста в %s: %r", locator, text)
        try:
            element = self.wait.until(EC.visibility_of_element_located(locator))
            element.clear()
            element.send_keys(text)
        except Exception as exc:
            self.log.error("Не удалось ввести текст в %s: %s", locator, exc)
            raise

    def wait_for_element(self, locator, timeout=10):

        self.log.debug("Жду появления элемента (%s с): %s", timeout, locator)
        return WebDriverWait(self.driver, timeout, poll_frequency=0.5).until(
            EC.presence_of_element_located(locator)
        )

    def wait_for_element_visible(self, locator, timeout=10):

        self.log.debug("Жду видимости элемента (%s с): %s", timeout, locator)
        return WebDriverWait(self.driver, timeout, poll_frequency=0.5).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_for_elements_visible(self, locator, timeout=10):

        self.log.debug("Жду видимости элементов (%s с): %s", timeout, locator)
        WebDriverWait(self.driver, timeout, poll_frequency=0.5).until(
            EC.visibility_of_any_elements_located(locator)
        )
        return self.driver.find_elements(*locator)

    def is_element_visible(self, locator, timeout=5):
        try:
            WebDriverWait(self.driver, timeout, poll_frequency=0.3).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def is_element_present(self, locator, timeout=3):

        try:
            WebDriverWait(self.driver, timeout, poll_frequency=0.3).until(
                EC.presence_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def open(self, url):
        self.log.info("Открываю страницу: %s", url)
        self.driver.get(url)

    def get_current_url(self):
        return self.driver.current_url

    def get_page_title(self):
        return self.driver.title

    def scroll_to_element(self, locator):
        self.log.debug("Прокручиваю к элементу: %s", locator)
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)

    def wait_for_url_contains(self, substring, timeout=10):
        self.log.info("Жду URL, содержащий %r (до %s с)", substring, timeout)
        WebDriverWait(self.driver, timeout).until(
            EC.url_contains(substring)
        )

    def wait_for_page_loaded(self, timeout=10):
        self.log.debug("Жду полной загрузки страницы (до %s с)", timeout)
        WebDriverWait(self.driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )