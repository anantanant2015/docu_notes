from pathlib import Path
from tempfile import TemporaryDirectory
import json
from unittest.mock import patch, MagicMock
from urllib.error import URLError

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from core.models import ImportedDocument, Topic, Category, Note
from core.models import DocumentCollection
from core.models import DocumentShare
from core.ai_service import AIService
from core.parsers import (
	ParserFactory,
	TextDocumentParser,
	PDFDocumentParser,
	EPUBDocumentParser,
	DOCXDocumentParser,
)


User = get_user_model()


class ParserFactoryTests(TestCase):
	def setUp(self):
		self.factory = ParserFactory()

	def test_returns_text_parser_for_txt_extension(self):
		parser = self.factory.get_parser(".txt")
		self.assertIsInstance(parser, TextDocumentParser)

	def test_returns_text_parser_for_md_extension(self):
		parser = self.factory.get_parser(".md")
		self.assertIsInstance(parser, TextDocumentParser)

	def test_returns_pdf_parser_for_pdf_extension(self):
		parser = self.factory.get_parser(".pdf")
		self.assertIsInstance(parser, PDFDocumentParser)

	def test_returns_epub_parser_for_epub_extension(self):
		parser = self.factory.get_parser(".epub")
		self.assertIsInstance(parser, EPUBDocumentParser)

	def test_returns_docx_parser_for_docx_extension(self):
		parser = self.factory.get_parser(".docx")
		self.assertIsInstance(parser, DOCXDocumentParser)

	def test_raises_for_unsupported_extension(self):
		with self.assertRaises(ValueError):
			self.factory.get_parser(".unknown")


class TextDocumentParserTests(TestCase):
	def test_parse_splits_content_into_sections(self):
		parser = TextDocumentParser()
		with TemporaryDirectory() as tmp_dir:
			file_path = Path(tmp_dir) / "notes.txt"
			file_path.write_text(
				"Section One\nDetail A\n\nSection Two\nDetail B",
				encoding="utf-8",
			)

			sections = parser.parse(file_path)

		self.assertEqual(len(sections), 2)
		self.assertEqual(sections[0].title, "Section One")
		self.assertIn("Detail B", sections[1].content)


class ImportDocumentsViewTests(TestCase):
	def setUp(self):
		self.user = User.objects.create_user(
			username="importer",
			email="importer@example.com",
			password="StrongPass123!",
		)
		self.client.login(username="importer", password="StrongPass123!")

	def test_upload_txt_document_creates_import_and_topics(self):
		upload = SimpleUploadedFile(
			"sample_notes.txt",
			b"Intro Section\nThis is a note.\n\nSecond Section\nMore content.",
			content_type="text/plain",
		)

		response = self.client.post(
			reverse("core:import_documents"),
			{"collection_name": "My Imports", "documents": upload},
			format="multipart",
		)

		self.assertRedirects(response, reverse("core:import_documents"))
		self.assertEqual(ImportedDocument.objects.filter(user=self.user).count(), 1)
		imported_document = ImportedDocument.objects.get(user=self.user)
		self.assertEqual(imported_document.status, "completed")
		self.assertGreaterEqual(Topic.objects.filter(source_document=imported_document).count(), 1)


class NoteFeaturesTests(TestCase):
	def setUp(self):
		self.user = User.objects.create_user(
			username="noteuser",
			email="noteuser@example.com",
			password="StrongPass123!",
		)
		self.client.login(username="noteuser", password="StrongPass123!")
		self.category = Category.add_root(name="Testing Notes")
		self.topic = Topic.objects.create(
			category=self.category,
			title="Topic A",
			content="Topic content",
		)

	def test_add_update_delete_note(self):
		add_response = self.client.post(
			reverse("core:add_note", kwargs={"pk": self.topic.id}),
			{
				"title": "My Note",
				"content": "Initial note content",
				"note_type": "text",
				"section_id": "intro",
				"position": 1,
				"is_shared": True,
			},
		)
		self.assertRedirects(add_response, reverse("core:topic_detail", kwargs={"pk": self.topic.id}))

		note = Note.objects.get(topic=self.topic, user=self.user, title="My Note")
		update_response = self.client.post(
			reverse("core:update_note", kwargs={"note_id": note.id}),
			{
				"title": "My Note Updated",
				"content": "Updated note content",
				"note_type": "code",
				"section_id": "intro",
				"position": 2,
				"is_shared": True,
			},
		)
		self.assertRedirects(update_response, reverse("core:topic_detail", kwargs={"pk": self.topic.id}))

		note.refresh_from_db()
		self.assertEqual(note.title, "My Note Updated")
		self.assertEqual(note.note_type, "code")

		delete_response = self.client.post(
			reverse("core:delete_note", kwargs={"note_id": note.id})
		)
		self.assertRedirects(delete_response, reverse("core:topic_detail", kwargs={"pk": self.topic.id}))
		self.assertFalse(Note.objects.filter(id=note.id).exists())

	def test_topic_detail_filters_notes_by_search_and_type(self):
		Note.objects.create(
			topic=self.topic,
			user=self.user,
			title="Python Tip",
			content="Use virtual environments",
			note_type="tip",
		)
		Note.objects.create(
			topic=self.topic,
			user=self.user,
			title="Warning Note",
			content="Do not hardcode secrets",
			note_type="warning",
		)

		response = self.client.get(
			reverse("core:topic_detail", kwargs={"pk": self.topic.id}),
			{"note_search": "python", "note_type": "tip"},
		)

		self.assertEqual(response.status_code, 200)
		notes = list(response.context["notes"])
		self.assertEqual(len(notes), 1)
		self.assertEqual(notes[0].title, "Python Tip")


class DocumentCollectionsTests(TestCase):
	def setUp(self):
		self.user = User.objects.create_user(
			username="collector",
			email="collector@example.com",
			password="StrongPass123!",
		)
		self.client.login(username="collector", password="StrongPass123!")

	def test_collections_page_shows_my_and_default_collections(self):
		DocumentCollection.objects.create(
			user=self.user,
			name="My Personal Docs",
			is_default=False,
		)
		DocumentCollection.objects.create(
			user=None,
			name="Default Python Notes",
			is_default=True,
		)

		response = self.client.get(reverse("core:collections"))
		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "My Personal Docs")
		self.assertContains(response, "Default Python Notes")

	def test_create_and_delete_collection(self):
		create_response = self.client.post(
			reverse("core:create_collection"),
			{"name": "Algorithms", "description": "Algo notes"},
		)
		self.assertRedirects(create_response, reverse("core:collections"))

		collection = DocumentCollection.objects.get(user=self.user, name="Algorithms")
		delete_response = self.client.post(
			reverse("core:delete_collection", kwargs={"collection_id": collection.id})
		)
		self.assertRedirects(delete_response, reverse("core:collections"))
		self.assertFalse(DocumentCollection.objects.filter(id=collection.id).exists())


class AIIntegrationTests(TestCase):
	def setUp(self):
		self.user = User.objects.create_user(
			username="aiuser",
			email="aiuser@example.com",
			password="StrongPass123!",
		)
		self.client.login(username="aiuser", password="StrongPass123!")
		self.category = Category.add_root(name="AI Topic Category")
		self.topic = Topic.objects.create(
			category=self.category,
			title="AI Topic",
			content="Python supports functions, classes, and modules.",
		)
		self.note = Note.objects.create(
			topic=self.topic,
			user=self.user,
			title="AI Note",
			content="Decorators wrap functions and extend behavior.",
			note_type="text",
		)

	def test_ai_summarize_endpoint(self):
		response = self.client.post(
			reverse("core:ai_summarize_notes"),
			data=json.dumps({"note_ids": [self.note.id], "length": "short"}),
			content_type="application/json",
		)
		self.assertEqual(response.status_code, 200)
		payload = response.json()
		self.assertIn("summary", payload)
		self.assertIn("provider", payload)

	def test_ai_explain_endpoint(self):
		response = self.client.post(
			reverse("core:ai_explain_content"),
			data=json.dumps(
				{
					"content": "A decorator is a callable that wraps another callable.",
					"level": "beginner",
				}
			),
			content_type="application/json",
		)
		self.assertEqual(response.status_code, 200)
		payload = response.json()
		self.assertIn("explanation", payload)

	def test_ai_qa_endpoint(self):
		response = self.client.post(
			reverse("core:ai_generate_qa"),
			data=json.dumps({"topic_id": self.topic.id, "count": 3}),
			content_type="application/json",
		)
		self.assertEqual(response.status_code, 200)
		payload = response.json()
		self.assertIn("qa", payload)

	def test_ai_rate_limit(self):
		url = reverse("core:ai_explain_content")
		payload = json.dumps({"content": "x", "level": "beginner"})

		last_status = 200
		for _ in range(21):
			response = self.client.post(url, data=payload, content_type="application/json")
			last_status = response.status_code

		self.assertEqual(last_status, 429)


class SearchDiscoveryTests(TestCase):
	def setUp(self):
		self.user = User.objects.create_user(
			username="searcher",
			email="searcher@example.com",
			password="StrongPass123!",
		)
		self.client.login(username="searcher", password="StrongPass123!")
		self.category = Category.add_root(name="Search Category")
		self.topic = Topic.objects.create(
			category=self.category,
			title="Python Functions",
			content="Functions help organize reusable code blocks.",
		)
		Note.objects.create(
			topic=self.topic,
			user=self.user,
			title="Tip Note",
			content="Use meaningful function names in Python.",
			note_type="tip",
		)

	def test_fulltext_search_returns_results(self):
		response = self.client.get(reverse("core:search"), {"q": "function", "mode": "fulltext"})
		self.assertEqual(response.status_code, 200)
		self.assertGreaterEqual(len(response.context["results"]), 1)

	def test_semantic_search_returns_ranked_results(self):
		response = self.client.get(reverse("core:search"), {"q": "python reusable code", "mode": "semantic"})
		self.assertEqual(response.status_code, 200)
		self.assertGreaterEqual(len(response.context["results"]), 1)

	def test_search_filters_by_note_type(self):
		response = self.client.get(
			reverse("core:search"),
			{"q": "python", "mode": "fulltext", "note_type": "tip"},
		)
		self.assertEqual(response.status_code, 200)
		self.assertTrue(any(item["kind"] == "note" for item in response.context["results"]))

	def test_search_highlighting_is_applied(self):
		response = self.client.get(reverse("core:search"), {"q": "python"})
		self.assertContains(response, "<mark>", html=False)


class CollaborationTests(TestCase):
	def setUp(self):
		self.owner = User.objects.create_user(
			username="owner",
			email="owner@example.com",
			password="StrongPass123!",
		)
		self.receiver = User.objects.create_user(
			username="receiver",
			email="receiver@example.com",
			password="StrongPass123!",
		)
		self.collection = DocumentCollection.objects.create(
			user=self.owner,
			name="Owner Collection",
		)
		self.document = ImportedDocument.objects.create(
			collection=self.collection,
			user=self.owner,
			title="Shared Doc",
			file_path="documents/shared_doc.txt",
			file_type="txt",
			file_size=128,
			status="completed",
		)

	def test_share_document_creates_share_relation(self):
		self.client.login(username="owner", password="StrongPass123!")
		response = self.client.post(
			reverse("core:share_document", kwargs={"document_id": self.document.id}),
			{"username": "receiver", "can_edit": "on"},
		)
		self.assertRedirects(response, reverse("core:collaboration"))
		share = DocumentShare.objects.get(document=self.document, shared_with=self.receiver)
		self.assertTrue(share.can_edit)

	def test_toggle_visibility_switches_public_state(self):
		self.client.login(username="owner", password="StrongPass123!")
		response = self.client.post(
			reverse(
				"core:toggle_document_visibility",
				kwargs={"document_id": self.document.id},
			)
		)
		self.assertRedirects(response, reverse("core:collaboration"))
		self.document.refresh_from_db()
		self.assertTrue(self.document.is_public)

	def test_topic_detail_includes_shared_notes(self):
		category = Category.add_root(name="Collab Category")
		topic = Topic.objects.create(category=category, title="Collab Topic", content="X")
		Note.objects.create(
			topic=topic,
			user=self.owner,
			title="Shared Note",
			content="Visible to collaborators",
			is_shared=True,
		)

		self.client.login(username="receiver", password="StrongPass123!")
		response = self.client.get(reverse("core:topic_detail", kwargs={"pk": topic.id}))
		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "Shared Note")


class TinyLlamaProviderTests(TestCase):
	@override_settings(AI_PROVIDER="tinyllama", TINYLLAMA_ENDPOINT="http://tiny-llm:8080/completion")
	@patch("core.ai_service.urllib_request.urlopen")
	def test_tinyllama_provider_returns_content(self, mock_urlopen):
		mock_response = MagicMock()
		mock_response.read.return_value = json.dumps({"content": "Tiny response"}).encode("utf-8")
		mock_context = MagicMock()
		mock_context.__enter__.return_value = mock_response
		mock_context.__exit__.return_value = False
		mock_urlopen.return_value = mock_context

		result = AIService().explain_content("Explain Python", level="beginner")
		self.assertEqual(result.provider, "tinyllama")
		self.assertIn("Tiny response", result.text)

	@override_settings(AI_PROVIDER="tinyllama", TINYLLAMA_ENDPOINT="http://tiny-llm:8080/completion")
	@patch("core.ai_service.urllib_request.urlopen")
	def test_tinyllama_provider_falls_back_on_error(self, mock_urlopen):
		mock_urlopen.side_effect = URLError("connection failure")
		result = AIService().summarize_notes(["alpha", "beta"], length="short")
		self.assertEqual(result.provider, "local-fallback")
		self.assertIn("Summary", result.text)
