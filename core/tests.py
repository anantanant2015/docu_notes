from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from core.models import ImportedDocument, Topic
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
