"""
Dedicated UI demo showcase suite.

Run locally in visible mode:
    RUN_SELENIUM_DEMO=1 SELENIUM_HEADLESS=0 SELENIUM_BROWSER=chrome \
    SELENIUM_DEMO_STEP_DELAY=1.2 python manage.py test tests.ui_demo -v 2
"""

from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import override_settings

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

from core.models import ImportedDocument, Note, Topic
from tests.selenium_base import SeleniumDemoBase


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
class FullFeatureUIDemoShowcaseTests(SeleniumDemoBase):
    def test_01_end_to_end_showcase_all_major_actions(self):
        User = get_user_model()

        self.demo_step("Register a new user")
        self.visit("/users/register/")
        self.fill(By.NAME, "username", "demo_showcase_user")
        self.fill(By.NAME, "email", "demo_showcase_user@example.com")
        self.fill(By.NAME, "first_name", "Show")
        self.fill(By.NAME, "last_name", "Case")
        self.fill(By.NAME, "password1", "DemoPass123!")
        self.fill(By.NAME, "password2", "DemoPass123!")
        self.click(By.CSS_SELECTOR, "button[type='submit']")
        self.wait_text("Verify Your Email")
        self.assertTrue(User.objects.filter(username="demo_showcase_user").exists())
        self.screenshot("01_register")

        self.demo_step("Login and update profile")
        self.login("demo_user", "DemoPass123!")
        self.visit("/users/profile/")
        self.wait_text("Edit Profile")
        self.fill(By.NAME, "first_name", "Demo")
        self.fill(By.NAME, "last_name", "Owner")
        bio_fields = self.driver.find_elements(By.NAME, "bio")
        if bio_fields:
            bio_fields[0].clear()
            bio_fields[0].send_keys("UI showcase run with full interaction coverage")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Save Changes')]")
        self.wait_text("updated successfully")
        self.screenshot("02_profile")

        self.demo_step("Import required demo PDF")
        self.visit("/imports/")
        self.fill(By.NAME, "collection_name", "[DEMO] Showcase Upload Collection")
        upload_input = self.wait_visible(By.ID, "documents")
        pdf_path = Path("temp/docs/Python_Succinctly.pdf")
        if not pdf_path.exists():
            pdf_path = Path("temp/docs/Python_Succintly.pdf")
        self.assertTrue(pdf_path.exists(), "Demo PDF file not found")
        upload_input.send_keys(str(pdf_path.resolve()))
        self.click(By.ID, "upload-btn")
        self.wait_text("Recent Imports")
        self.wait_text("Python Succinctly")
        self.assertTrue(ImportedDocument.objects.filter(title__icontains="Python Succinctly").exists())
        self.screenshot("03_import")

        self.demo_step("Notes CRUD, filtering, and threaded reply")
        topic = Topic.objects.order_by("created_at").first()
        self.assertIsNotNone(topic)
        self.visit(f"/topic/{topic.id}/")

        self.fill(By.NAME, "title", "[DEMO] Showcase Note")
        self.fill(By.CSS_SELECTOR, "textarea[name='content']", "Created during showcase run")
        self.fill(By.NAME, "position", "1")
        add_form = self.driver.find_element(
            By.XPATH,
            "//form[.//textarea[@name='content' and @data-rich-editor='true']]",
        )
        self.driver.execute_script("arguments[0].submit();", add_form)
        self._pace()
        WebDriverWait(self.driver, self.wait_seconds).until(
            lambda _driver: Note.objects.filter(title="[DEMO] Showcase Note").exists()
        )
        note = Note.objects.filter(title="[DEMO] Showcase Note").order_by("-id").first()
        self.assertIsNotNone(note)

        self.visit(f"/topic/{topic.id}/?edit_note={note.id}#notes")
        self.fill(By.NAME, "title", "[DEMO] Showcase Note Updated")
        self.fill(By.CSS_SELECTOR, "textarea[name='content']", "Updated during showcase run")
        self.fill(By.NAME, "position", "2")
        update_form = self.driver.find_element(
            By.XPATH,
            "//form[.//textarea[@name='content' and @data-rich-editor='true']]",
        )
        self.driver.execute_script("arguments[0].submit();", update_form)
        self._pace()
        WebDriverWait(self.driver, self.wait_seconds).until(
            lambda _driver: Note.objects.filter(title="[DEMO] Showcase Note Updated").exists()
        )

        self.fill(By.NAME, "note_search", "Showcase")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Filter')]")
        self.wait_text("Showcase Note Updated")

        reply_boxes = self.driver.find_elements(By.CSS_SELECTOR, "input[name='content'][placeholder='Write a reply...']")
        if reply_boxes:
            reply_input = self.wait_visible(By.CSS_SELECTOR, "input[name='content'][placeholder='Write a reply...']")
            reply_input.clear()
            reply_input.send_keys("Threaded reply from showcase")
            reply_input.send_keys(Keys.RETURN)
            WebDriverWait(self.driver, self.wait_seconds).until(
                lambda _driver: Note.objects.filter(content__icontains="Threaded reply from showcase").exists()
            )

        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Delete')]")
        WebDriverWait(self.driver, self.wait_seconds).until(
            lambda _driver: not Note.objects.filter(title="[DEMO] Showcase Note Updated").exists()
        )
        self.screenshot("04_notes")

        self.demo_step("Collection management actions")
        self.visit("/collections/")
        self.fill(By.NAME, "name", "[DEMO] Showcase Temp Collection")
        self.fill(By.NAME, "description", "temporary showcase collection")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Create')]")
        self.wait_text("Collection")
        self.wait_text("Showcase Temp Collection")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Delete')]")
        self.wait_text("Collection deleted")
        self.screenshot("05_collections")

        self.demo_step("AI feature actions")
        self.visit("/search/")
        explain_result = self.fetch_json(
            f"{self.live_server_url}/api/ai/explain/",
            {"content": "Functions in Python group reusable logic.", "level": "beginner"},
        )
        self.assertEqual(explain_result["status"], 200)
        self.assertIn("explanation", explain_result["data"])

        qa_result = self.fetch_json(
            f"{self.live_server_url}/api/ai/qa/",
            {"content": "Decorators wrap callables.", "count": 3},
        )
        self.assertEqual(qa_result["status"], 200)
        self.assertIn("qa", qa_result["data"])

        summarize_result = self.fetch_json(
            f"{self.live_server_url}/api/ai/summarize/",
            {"notes": ["Prefer clear names", "Write tests for critical paths"]},
        )
        self.assertEqual(summarize_result["status"], 200)
        self.assertIn("summary", summarize_result["data"])
        self.screenshot("06_ai")

        self.demo_step("Search and discovery actions")
        self.visit("/search/?q=python&mode=fulltext")
        self.wait_text("Search Results")
        self.assertGreater(len(self.driver.find_elements(By.TAG_NAME, "mark")), 0)
        self.visit("/search/?q=reusable+logic&mode=semantic")
        self.wait_text("Search Results")
        self.screenshot("07_search")

        self.demo_step("Collaboration owner actions")
        self.visit("/collaboration/")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Toggle Public/Private')]")
        self.wait_text("is now")
        username_input = self.wait_visible(By.NAME, "username")
        username_input.clear()
        username_input.send_keys("demo_collaborator")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Share')]")
        self.wait_text("Shared")
        self.screenshot("08_collab_owner")

        self.demo_step("Collaboration collaborator actions")
        self.logout()
        self.login("demo_collaborator", "DemoPass123!")
        self.visit("/collaboration/")
        self.wait_text("Shared With Me")
        self.assertIn("Python Succinctly", self.driver.page_source)
        self.screenshot("09_collab_collaborator")

        self.demo_step("UX actions: theme and keyboard shortcuts")
        self.visit("/")
        html = self.driver.find_element(By.TAG_NAME, "html")
        before_theme = html.get_attribute("data-theme")
        self.driver.find_element(By.TAG_NAME, "body").send_keys("d")
        html = self.driver.find_element(By.TAG_NAME, "html")
        after_theme = html.get_attribute("data-theme")
        self.assertNotEqual(before_theme, after_theme)

        self.driver.find_element(By.TAG_NAME, "body").send_keys("/")
        active = self.driver.switch_to.active_element
        self.assertEqual(active.get_attribute("id"), "topic-filter")
        self.screenshot("10_ux")
