"""
Selenium demo playback tests for end-to-end UI feature demonstration.

Run manually for demo mode:
    RUN_SELENIUM_DEMO=1 python manage.py test tests.ui_automation -v 2
"""

from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import override_settings

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from core.models import ImportedDocument, Note, Topic
from tests.selenium_base import SeleniumDemoBase


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
class SeleniumFeatureDemoTests(SeleniumDemoBase):
    def test_01_full_feature_demo_playback(self):
        User = get_user_model()

        # 1) Register flow (email verification screen)
        self.demo_step("Register a new user")
        self.visit("/users/register/")
        self.fill(By.NAME, "username", "demo_new_user")
        self.fill(By.NAME, "email", "demo_new_user@example.com")
        self.fill(By.NAME, "first_name", "Demo")
        self.fill(By.NAME, "last_name", "Viewer")
        self.fill(By.NAME, "password1", "DemoPass123!")
        self.fill(By.NAME, "password2", "DemoPass123!")
        self.click(By.CSS_SELECTOR, "button[type='submit']")
        self.wait_text("Verify Your Email")
        self.screenshot("01_register_verification")

        self.assertTrue(User.objects.filter(username="demo_new_user").exists())

        # 2) Login + profile management
        self.demo_step("Login and update profile")
        self.login("demo_user", "DemoPass123!")
        self.visit("/users/profile/")
        self.wait_text("Edit Profile")
        self.fill(By.NAME, "first_name", "Demo")
        bio_fields = self.driver.find_elements(By.NAME, "bio")
        if bio_fields:
            bio_fields[0].clear()
            bio_fields[0].send_keys("Demo playback profile update")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Save Changes')]")
        self.wait_text("updated successfully")
        self.screenshot("02_profile_update")

        # 3) Import documents using required demo PDF
        self.demo_step("Import demo PDF")
        self.visit("/imports/")
        self.fill(By.NAME, "collection_name", "[DEMO] UI Upload Collection")
        upload_input = self.wait_visible(By.ID, "documents")

        pdf_path = Path("temp/docs/Python_Succinctly.pdf")
        if not pdf_path.exists():
            pdf_path = Path("temp/docs/Python_Succintly.pdf")
        self.assertTrue(pdf_path.exists(), "Demo PDF file not found")

        upload_input.send_keys(str(pdf_path.resolve()))
        self.click(By.ID, "upload-btn")
        self.wait_text("Recent Imports")
        self.wait_text("Python Succinctly")
        self.screenshot("03_import_pdf")

        self.assertTrue(ImportedDocument.objects.filter(title__icontains="Python Succinctly").exists())

        # 4) Notes CRUD + filter/search + threaded reply
        self.demo_step("Create, update, filter, reply, and delete note")
        topic = Topic.objects.order_by("created_at").first()
        self.assertIsNotNone(topic)
        self.visit(f"/topic/{topic.id}/")

        self.fill(By.NAME, "title", "[DEMO] Selenium Note")
        self.fill(By.CSS_SELECTOR, "textarea[name='content']", "This note was added by Selenium demo playback.")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Add Note')]")
        self.wait_text("Note added successfully")
        self.screenshot("04_note_created")

        note = Note.objects.filter(title="[DEMO] Selenium Note").order_by("-id").first()
        self.assertIsNotNone(note)

        self.visit(f"/topic/{topic.id}/?edit_note={note.id}#notes")
        self.fill(By.NAME, "title", "[DEMO] Selenium Note Updated")
        self.fill(By.CSS_SELECTOR, "textarea[name='content']", "This note was updated by Selenium demo playback.")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Update Note')]")
        self.wait_text("Note updated successfully")
        self.screenshot("05_note_updated")

        self.fill(By.NAME, "note_search", "Updated")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Filter')]")
        self.wait_text("Selenium Note Updated")

        reply_boxes = self.driver.find_elements(By.CSS_SELECTOR, "input[name='content'][placeholder='Write a reply...']")
        if reply_boxes:
            reply_boxes[0].send_keys("Demo threaded reply")
            reply_boxes[0].send_keys(Keys.RETURN)
            self.wait_text("Note added successfully")

        self.screenshot("06_note_filter_reply")

        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Delete')]")
        self.wait_text("Note deleted")

        # 5) Collections (my/default + create/delete)
        self.demo_step("Create and delete collection")
        self.visit("/collections/")
        self.fill(By.NAME, "name", "[DEMO] Temp Selenium Collection")
        self.fill(By.NAME, "description", "temporary collection from selenium")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Create')]")
        self.wait_text("Collection")
        self.wait_text("Temp Selenium Collection")
        self.screenshot("07_collections_create")

        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Delete')]")
        self.wait_text("Collection deleted")

        # 6) AI API flows (summarize/explain/qa)
        self.demo_step("Run AI summarize/explain/qa endpoints")
        self.visit("/search/")
        explain_result = self.fetch_json(
            f"{self.live_server_url}/api/ai/explain/",
            {"content": "Python functions group reusable logic.", "level": "beginner"},
        )
        self.assertEqual(explain_result["status"], 200)
        self.assertIn("explanation", explain_result["data"])

        qa_result = self.fetch_json(
            f"{self.live_server_url}/api/ai/qa/",
            {"content": "A function can accept parameters and return values.", "count": 3},
        )
        self.assertEqual(qa_result["status"], 200)
        self.assertIn("qa", qa_result["data"])

        summarize_result = self.fetch_json(
            f"{self.live_server_url}/api/ai/summarize/",
            {"notes": ["Use clear variable names", "Refactor repetitive logic into functions"]},
        )
        self.assertEqual(summarize_result["status"], 200)
        self.assertIn("summary", summarize_result["data"])
        self.screenshot("08_ai_api_calls")

        # 7) Search & discovery (full text + semantic + highlight)
        self.demo_step("Run full-text and semantic search")
        self.visit("/search/?q=python&mode=fulltext")
        self.wait_text("Search Results")
        self.assertGreater(len(self.driver.find_elements(By.TAG_NAME, "mark")), 0)

        self.visit("/search/?q=reusable+logic&mode=semantic")
        self.wait_text("Search Results")
        self.screenshot("09_search_discovery")

        # 8) Collaboration (share + visibility)
        self.demo_step("Toggle visibility and share document")
        self.visit("/collaboration/")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Toggle Public/Private')]")
        self.wait_text("is now")

        username_input = self.wait_visible(By.NAME, "username")
        username_input.clear()
        username_input.send_keys("demo_collaborator")
        self.click(By.XPATH, "//button[contains(normalize-space(.), 'Share')]")
        self.wait_text("Shared")
        self.screenshot("10_collaboration")

        # 9) UX features: dark mode + keyboard shortcuts
        self.demo_step("Verify theme toggle and keyboard shortcut")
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
        self.screenshot("11_ux_shortcuts")
