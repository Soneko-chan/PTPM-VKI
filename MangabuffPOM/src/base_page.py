from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class BasePage:

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10, poll_frequency=0.5)
        self.short_wait = WebDriverWait(driver, 5, poll_frequency=0.3)

    def find_element(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_elements(self, locator):

        self.wait.until(EC.presence_of_element_located(locator))
        return self.driver.find_elements(*locator)

    def click(self, locator):

        element = self.wait.until(EC.element_to_be_clickable(locator))
        element.click()

    def send_keys(self, locator, text):

        element = self.wait.until(EC.visibility_of_element_located(locator))
        element.clear()
        element.send_keys(text)

    def wait_for_element(self, locator, timeout=10):

        return WebDriverWait(self.driver, timeout, poll_frequency=0.5).until(
            EC.presence_of_element_located(locator)
        )

    def wait_for_element_visible(self, locator, timeout=10):

        return WebDriverWait(self.driver, timeout, poll_frequency=0.5).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_for_elements_visible(self, locator, timeout=10):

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
        self.driver.get(url)

    def get_current_url(self):
        return self.driver.current_url

    def get_page_title(self):
        return self.driver.title

    def scroll_to_element(self, locator):
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)

    def wait_for_url_contains(self, substring, timeout=10):
        WebDriverWait(self.driver, timeout).until(
            EC.url_contains(substring)
        )

    def wait_for_page_loaded(self, timeout=10):
        WebDriverWait(self.driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )