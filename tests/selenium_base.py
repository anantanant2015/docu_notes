import os
import time
from datetime import datetime
from pathlib import Path
import unittest

from django.core.management import call_command
from django.test import LiveServerTestCase

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class SeleniumDemoBase(LiveServerTestCase):
    driver = None
    wait_seconds = 20
    headless = True
    step_delay = 0.0
    verbose_steps = False

    @classmethod
    def setUpClass(cls):
        if os.getenv("RUN_SELENIUM_DEMO", "0").lower() not in {"1", "true", "yes"}:
            raise unittest.SkipTest(
                "Set RUN_SELENIUM_DEMO=1 to execute Selenium demo tests"
            )

        super().setUpClass()
        cls.headless = os.getenv("SELENIUM_HEADLESS", "1").lower() in {"1", "true", "yes"}
        default_delay = "0" if cls.headless else "0.8"
        cls.step_delay = float(os.getenv("SELENIUM_DEMO_STEP_DELAY", default_delay))
        cls.verbose_steps = os.getenv("SELENIUM_VERBOSE_STEPS", "1").lower() in {
            "1",
            "true",
            "yes",
        }
        cls.artifacts_dir = cls._init_artifacts_dir()
        cls.driver = cls._build_driver()
        cls.driver.set_window_size(1440, 960)
        cls.driver.implicitly_wait(3)

    @classmethod
    def tearDownClass(cls):
        if cls.driver:
            cls.driver.quit()
        super().tearDownClass()

    def setUp(self):
        call_command("seed_demo_data", reset=True)

    @classmethod
    def _init_artifacts_dir(cls):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = Path("temp/demo-artifacts/selenium") / timestamp
        path.mkdir(parents=True, exist_ok=True)
        return path

    @classmethod
    def _build_driver(cls):
        browser = os.getenv("SELENIUM_BROWSER", "chrome").lower()
        headless = os.getenv("SELENIUM_HEADLESS", "1").lower() in {"1", "true", "yes"}

        if browser == "firefox":
            options = webdriver.FirefoxOptions()
            if headless:
                options.add_argument("--headless")
            try:
                return webdriver.Firefox(options=options)
            except Exception as exc:
                raise unittest.SkipTest(f"Firefox driver unavailable: {exc}")

        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

        try:
            return webdriver.Chrome(options=options)
        except Exception as exc:
            raise unittest.SkipTest(f"Chrome driver unavailable: {exc}")

    def visit(self, path: str):
        if self.verbose_steps:
            print(f"[demo] visit {path}")
        self.driver.get(f"{self.live_server_url}{path}")
        self._pace()

    def wait_visible(self, by: By, selector: str, timeout: int | None = None):
        return WebDriverWait(self.driver, timeout or self.wait_seconds).until(
            EC.visibility_of_element_located((by, selector))
        )

    def wait_clickable(self, by: By, selector: str, timeout: int | None = None):
        return WebDriverWait(self.driver, timeout or self.wait_seconds).until(
            EC.element_to_be_clickable((by, selector))
        )

    def click(self, by: By, selector: str):
        element = self.wait_clickable(by, selector)
        try:
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
                element,
            )
            element.click()
        except ElementClickInterceptedException:
            self.driver.execute_script("arguments[0].click();", element)
        self._pace()
        return element

    def fill(self, by: By, selector: str, value: str, clear: bool = True):
        try:
            element = self.wait_visible(by, selector)
            if clear:
                element.clear()
            element.send_keys(value)
        except TimeoutException:
            element = WebDriverWait(self.driver, self.wait_seconds).until(
                EC.presence_of_element_located((by, selector))
            )
            initial_value = "" if clear else (element.get_attribute("value") or "")
            composed_value = f"{initial_value}{value}"
            self.driver.execute_script(
                "const el = arguments[0];"
                "const text = arguments[1];"
                "const isRichEditor = el.tagName === 'TEXTAREA' && el.dataset.richEditor === 'true';"
                "if (isRichEditor) {"
                "  const wrapper = el.closest('form') || document;"
                "  const cmHost = wrapper.querySelector('.CodeMirror');"
                "  if (cmHost && cmHost.CodeMirror) {"
                "    cmHost.CodeMirror.setValue(text);"
                "    cmHost.CodeMirror.save();"
                "  }"
                "}"
                "el.value = text;"
                "el.dispatchEvent(new Event('input', {bubbles: true}));"
                "el.dispatchEvent(new Event('change', {bubbles: true}));",
                element,
                composed_value,
            )
        self._pace()
        return element

    def _pace(self):
        if self.step_delay > 0:
            time.sleep(self.step_delay)

    def demo_step(self, label: str):
        if self.verbose_steps:
            print(f"\n[demo] {label}")
        self._pace()

    def login(self, username: str = "demo_user", password: str = "DemoPass123!"):
        self.demo_step(f"Login as {username}")
        self.visit("/users/login/")
        self.fill(By.NAME, "username", username)
        self.fill(By.NAME, "password", password)
        self.click(By.CSS_SELECTOR, "button[type='submit']")
        try:
            WebDriverWait(self.driver, self.wait_seconds).until(
                lambda driver: "/users/login/" not in driver.current_url
            )
        except TimeoutException:
            self.screenshot("login_failure")
            raise AssertionError("Login did not complete successfully for demo user")

    def logout(self):
        self.demo_step("Logout current user")
        self.visit("/")
        self.click(By.ID, "userDropdown")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Logout')]")
        WebDriverWait(self.driver, self.wait_seconds).until(
            lambda driver: "/users/login/" in driver.current_url
        )

    def screenshot(self, name: str):
        safe_name = name.replace(" ", "_").lower()
        target = self.artifacts_dir / f"{safe_name}.png"
        self.driver.save_screenshot(str(target))
        return target

    def wait_text(self, text: str, timeout: int | None = None):
        return WebDriverWait(self.driver, timeout or self.wait_seconds).until(
            lambda driver: text in driver.page_source
        )

    def fetch_json(self, endpoint: str, payload: dict):
        script = """
            const done = arguments[0];
            const endpoint = arguments[1];
            const payload = arguments[2];
            const csrfToken = (document.cookie.match(/csrftoken=([^;]+)/) || [])[1] || '';

            fetch(endpoint, {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken,
              },
              body: JSON.stringify(payload),
              credentials: 'same-origin',
            })
            .then(async (resp) => {
              let data = {};
              try { data = await resp.json(); } catch (e) {}
              done({ status: resp.status, data });
            })
            .catch((err) => done({ status: 0, data: { error: String(err) } }));
        """
        return self.driver.execute_async_script(script, endpoint, payload)

    def robust_click_by_text(self, text: str):
        xpath = (
            "//a[contains(normalize-space(.), '%s')] | "
            "//button[contains(normalize-space(.), '%s')]"
        ) % (text, text)
        try:
            element = self.wait_clickable(By.XPATH, xpath)
        except TimeoutException:
            raise AssertionError(f"Element with text '{text}' not found/clickable")
        element.click()
        return element
