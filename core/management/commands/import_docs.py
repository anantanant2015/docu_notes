"""
Management command to import learning content from PDF, CSV, and markdown/text files.

Idempotent import logic using update_or_create pattern.
Source directory: temp/docs/

Usage:
    python3 manage.py import_docs --source temp/docs --clear
"""

import os
import csv
from pathlib import Path
from django.core.management.base import BaseCommand
import pandas as pd

from core.models import Category, Topic, Note, Question, Choice
from core.parsers import ParserFactory


class Command(BaseCommand):
    help = "Import learning content from PDF, CSV, and text files in temp/docs/"

    def add_arguments(self, parser):
        parser.add_argument(
            "--source",
            type=str,
            default="temp/docs",
            help="Source directory for import (default: temp/docs)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing data before import",
        )
        parser.add_argument(
            "--xlsx-only",
            action="store_true",
            help="Import only .xlsx files and skip other formats",
        )

    def handle(self, *args, **options):
        self.parser_factory = ParserFactory()
        source_dir = Path(options["source"])

        if not source_dir.exists():
            self.stdout.write(
                self.style.ERROR(f"Source directory not found: {source_dir}")
            )
            return

        if options["clear"]:
            self.stdout.write(self.style.WARNING("Clearing existing data..."))
            Category.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("✓ Data cleared"))

        self.stdout.write(self.style.SUCCESS("🚀 Starting data import..."))

        # Import XLSX files first
        self.import_xlsx_files(source_dir)

        if options.get("xlsx_only"):
            self.stdout.write(self.style.SUCCESS("✅ Import completed successfully!"))
            return

        # Import CSV files (Q&A and Notes)
        self.import_csv_files(source_dir)

        # Import PDF files
        self.import_pdf_files(source_dir)

        # Import EPUB files
        self.import_epub_files(source_dir)

        # Import DOCX files
        self.import_docx_files(source_dir)

        # Import text/markdown files
        self.import_text_files(source_dir)

        self.stdout.write(self.style.SUCCESS("✅ Import completed successfully!"))

    def import_csv_files(self, source_dir):
        """Import Q&A and notes from CSV files"""
        csv_files = list(source_dir.glob("*.csv"))

        if not csv_files:
            self.stdout.write(self.style.WARNING("⚠️  No CSV files found"))
            return

        self.stdout.write(self.style.WARNING("\n📄 Processing CSV files..."))

        for csv_file in csv_files:
            self.stdout.write(f"  Processing: {csv_file.name}")

            try:
                # Try reading with pandas first
                df = pd.read_csv(csv_file)

                for idx, row in df.iterrows():
                    # Determine if this is a Q&A or note based on columns
                    if "question" in df.columns and "answer" in df.columns:
                        self._import_question_from_row(dict(row))
                    elif "topic" in df.columns and "content" in df.columns:
                        self._import_note_from_row(dict(row))

                self.stdout.write(
                    self.style.SUCCESS(f"  ✓ {csv_file.name}: {len(df)} rows imported")
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"  ✗ Error processing {csv_file.name}: {str(e)}")
                )

    def import_pdf_files(self, source_dir):
        """Extract text and structure from PDF files"""
        pdf_files = list(source_dir.glob("*.pdf"))

        if not pdf_files:
            self.stdout.write(self.style.WARNING("⚠️  No PDF files found"))
            return

        self.stdout.write(self.style.WARNING("\n📕 Processing PDF files..."))

        for pdf_file in pdf_files:
            self.stdout.write(f"  Processing: {pdf_file.name}")

            try:
                parser = self.parser_factory.get_parser(pdf_file.suffix)
                sections = parser.parse(pdf_file)

                # Create category from PDF filename
                category_name = pdf_file.stem.replace("_", " ").title()
                category, created = self._get_or_create_root_category(
                    name=category_name,
                    description=f"Content extracted from {pdf_file.name}",
                )
                status = "(new)" if created else "(existing)"

                topic_count = 0
                for section in sections:
                    self._save_topic(category, section.title, section.content)
                    topic_count += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"  ✓ {pdf_file.name} {status}: "
                        f"{topic_count} topics extracted"
                    )
                )

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"  ✗ Error processing {pdf_file.name}: {str(e)}")
                )

    def import_epub_files(self, source_dir):
        """Extract text and structure from EPUB files"""
        epub_files = list(source_dir.glob("*.epub"))

        if not epub_files:
            self.stdout.write(self.style.WARNING("⚠️  No EPUB files found"))
            return

        self.stdout.write(self.style.WARNING("\n📘 Processing EPUB files..."))

        for epub_file in epub_files:
            self.stdout.write(f"  Processing: {epub_file.name}")

            try:
                parser = self.parser_factory.get_parser(epub_file.suffix)
                sections = parser.parse(epub_file)

                category_name = epub_file.stem.replace("_", " ").title()
                category, created = self._get_or_create_root_category(
                    name=category_name,
                    description=f"Content extracted from {epub_file.name}",
                )
                status = "(new)" if created else "(existing)"

                topic_count = 0
                for section in sections:
                    self._save_topic(category, section.title, section.content)
                    topic_count += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"  ✓ {epub_file.name} {status}: "
                        f"{topic_count} topics extracted"
                    )
                )

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"  ✗ Error processing {epub_file.name}: {str(e)}")
                )

    def import_docx_files(self, source_dir):
        """Extract text and structure from DOCX files"""
        docx_files = list(source_dir.glob("*.docx"))

        if not docx_files:
            self.stdout.write(self.style.WARNING("⚠️  No DOCX files found"))
            return

        self.stdout.write(self.style.WARNING("\n📙 Processing DOCX files..."))

        for docx_file in docx_files:
            self.stdout.write(f"  Processing: {docx_file.name}")

            try:
                parser = self.parser_factory.get_parser(docx_file.suffix)
                sections = parser.parse(docx_file)

                category_name = docx_file.stem.replace("_", " ").title()
                category, created = self._get_or_create_root_category(
                    name=category_name,
                    description=f"Content extracted from {docx_file.name}",
                )
                status = "(new)" if created else "(existing)"

                topic_count = 0
                for section in sections:
                    self._save_topic(category, section.title, section.content)
                    topic_count += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"  ✓ {docx_file.name} {status}: "
                        f"{topic_count} topics extracted"
                    )
                )

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"  ✗ Error processing {docx_file.name}: {str(e)}")
                )

    def import_text_files(self, source_dir):
        """Import markdown and text files"""
        text_files = list(source_dir.glob("*.txt")) + list(source_dir.glob("*.md"))

        if not text_files:
            self.stdout.write(self.style.WARNING("⚠️  No text/markdown files found"))
            return

        self.stdout.write(self.style.WARNING("\n📝 Processing text/markdown files..."))

        for text_file in text_files:
            self.stdout.write(f"  Processing: {text_file.name}")

            try:
                parser = self.parser_factory.get_parser(text_file.suffix)
                sections = parser.parse(text_file)

                # Create category from filename
                category_name = text_file.stem.replace("_", " ").title()
                category, created = self._get_or_create_root_category(
                    name=category_name, description=f"Content from {text_file.name}"
                )
                status = "(new)" if created else "(existing)"

                topic_count = 0

                for section in sections[:50]:  # Limit to 50 topics per file
                    if len(section.title) > 3:
                        self._save_topic(category, section.title, section.content)
                        topic_count += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"  ✓ {text_file.name} {status}: "
                        f"{topic_count} topics imported"
                    )
                )

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"  ✗ Error processing {text_file.name}: {str(e)}")
                )

    def import_xlsx_files(self, source_dir):
        """Import tree-like notes from XLSX files"""
        xlsx_files = list(source_dir.glob("*.xlsx"))

        if not xlsx_files:
            self.stdout.write(self.style.WARNING("⚠️  No XLSX files found"))
            return

        self.stdout.write(self.style.WARNING("\n📗 Processing XLSX files..."))

        for xlsx_file in xlsx_files:
            self.stdout.write(f"  Processing: {xlsx_file.name}")

            try:
                df = pd.read_excel(xlsx_file, header=None)
                stem = xlsx_file.stem.lower()
                if "py-notes" in stem or "py notes" in stem:
                    topic_count = self._import_py_notes_xlsx(df, xlsx_file.name)
                else:
                    topic_count = self._import_tree_xlsx(df, xlsx_file.name)
                self.stdout.write(
                    self.style.SUCCESS(
                        f"  ✓ {xlsx_file.name}: {topic_count} topics imported"
                    )
                )

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f"  ✗ Error processing {xlsx_file.name}: {str(e)}")
                )

    def _import_tree_xlsx(self, df, source_name):
        """Import notes from a lesson/chapter/heading tree into HTML content."""
        import html
        import json

        current_lesson = None
        current_chapter = None
        current_heading = None
        current_category = None
        chapter_order = 0

        content_lines = []
        topic_count = 0

        def escape(value):
            return html.escape(self._cell_to_text(value))

        notes_open = False
        code_buffer = []
        html_buffer = []
        html_open = False

        def open_notes():
            nonlocal notes_open
            if not notes_open:
                content_lines.append("<div class=\"notes-block\"><h4>Notes</h4><ul>")
                notes_open = True

        def close_notes():
            nonlocal notes_open
            if notes_open:
                content_lines.append("</ul></div>")
                notes_open = False

        def add_note(text):
            cleaned = text.lstrip("/").strip()
            if cleaned:
                open_notes()
                content_lines.append(f"<li>{escape(cleaned)}</li>")

        def open_html():
            nonlocal html_open
            if not html_open:
                html_open = True

        def flush_html():
            nonlocal html_buffer, html_open
            if not html_buffer:
                html_open = False
                return
            close_notes()
            flush_code()
            code_html = "\n".join(html_buffer)
            content_lines.append(
                "<pre class=\"code-block\"><code class=\"language-html\">"
                + escape(code_html)
                + "</code></pre>"
            )
            html_buffer = []
            html_open = False

        def flush_code():
            nonlocal code_buffer
            if not code_buffer:
                return
            close_notes()
            code_html = "\n".join(code_buffer)
            content_lines.append(
                "<pre class=\"code-block\"><code class=\"language-python\">"
                + escape(code_html)
                + "</code></pre>"
            )
            code_buffer = []

        def flush_topic():
            nonlocal content_lines, topic_count
            if not current_category or not current_chapter:
                return
            flush_html()
            content = "\n".join(content_lines).strip() or escape(current_chapter)
            self._save_topic(current_category, current_chapter, content, order=chapter_order)
            topic_count += 1
            content_lines = []

        for _, row in df.iterrows():
            if row.isna().all():
                continue

            lesson = row.iloc[0] if len(row) > 0 else None
            chapter = row.iloc[1] if len(row) > 1 else None
            heading = row.iloc[2] if len(row) > 2 else None
            description = row.iloc[3] if len(row) > 3 else None

            if pd.notna(lesson):
                new_lesson = self._cell_to_text(lesson)
                if new_lesson != current_lesson:
                    flush_topic()
                    current_lesson = new_lesson
                    current_category, _ = self._get_or_create_root_category(
                        name=current_lesson,
                        description=f"Imported from {source_name}",
                    )
                    current_chapter = None
                    current_heading = None
                    chapter_order = 0
                    content_lines = []

            if pd.notna(chapter):
                new_chapter = self._cell_to_text(chapter)
                if new_chapter != current_chapter:
                    flush_topic()
                    current_chapter = new_chapter
                    current_heading = None
                    chapter_order += 1
                    content_lines = []

            if not current_category or not current_chapter:
                continue

            if pd.notna(heading):
                new_heading = self._cell_to_text(heading)
                if new_heading != current_heading:
                    close_notes()
                    flush_code()
                    current_heading = new_heading
                    content_lines.append(f"<h3 class=\"subheading\">{escape(current_heading)}</h3>")

            desc_text = None
            if pd.notna(description):
                desc_value = self._cell_to_text(description)
                if desc_value.startswith("//"):
                    add_note(desc_value)
                elif self._is_single_html_tag(desc_value):
                    flush_code()
                    close_notes()
                    flush_html()
                    content_lines.append(f"<h4 class=\"tag-heading\">{escape(desc_value)}</h4>")
                elif self._is_html_snippet(desc_value):
                    open_html()
                    html_buffer.append(desc_value)
                    if self._ends_html_block(desc_value):
                        flush_html()
                else:
                    desc_text = desc_value

            right_cells = []
            deep_cells = []
            for idx, value in enumerate(row.iloc[4:], start=4):
                if pd.isna(value):
                    continue
                text = self._cell_to_text(value)
                if text.startswith("//"):
                    add_note(text)
                elif self._is_single_html_tag(text):
                    flush_code()
                    close_notes()
                    flush_html()
                    content_lines.append(f"<h4 class=\"tag-heading\">{escape(text)}</h4>")
                elif self._is_html_snippet(text):
                    open_html()
                    html_buffer.append(text)
                    if self._ends_html_block(text):
                        flush_html()
                else:
                    right_cells.append(text)
                    if idx >= 5:
                        deep_cells.append(text)

            if desc_text and not right_cells:
                if self._is_code_line(desc_text):
                    code_buffer.append(desc_text)
                else:
                    flush_code()
                    close_notes()
                    flush_html()
                    content_lines.append(f"<p class=\"description\">{escape(desc_text)}</p>")
            elif desc_text and right_cells:
                flush_code()
                close_notes()
                flush_html()
                if all(self._is_code_line(item) for item in right_cells):
                    code_buffer.extend(right_cells)
                else:
                    items = "".join(f"<li>{escape(item)}</li>" for item in right_cells)
                    content_lines.append(
                        f"<div class=\"detail-block\"><div class=\"detail-title\">{escape(desc_text)}</div><ul>{items}</ul></div>"
                    )
                    if len(deep_cells) > 1:
                        payload = json.dumps(
                            {"label": desc_text, "items": right_cells},
                            ensure_ascii=True,
                            indent=2,
                        )
                        content_lines.append(f"<pre class=\"json-block\">{escape(payload)}</pre>")
            elif right_cells:
                if all(self._is_code_line(item) for item in right_cells):
                    code_buffer.extend(right_cells)
                else:
                    flush_code()
                    close_notes()
                    flush_html()
                    items = "".join(f"<li>{escape(item)}</li>" for item in right_cells)
                    content_lines.append(
                        f"<div class=\"detail-block\"><ul>{items}</ul></div>"
                    )

        flush_code()
        close_notes()
        flush_html()
        flush_topic()
        return topic_count

    def _import_py_notes_xlsx(self, df, source_name):
        """Import PY-Notes where column A is heading and B is bullet text."""
        import html

        category, _ = self._get_or_create_root_category(
            name="PY Notes",
            description=f"Imported from {source_name}",
        )

        current_title = None
        content_lines = []
        topic_count = 0
        topic_order = 0
        table_headers = None
        table_rows = []
        notes_open = False
        code_buffer = []
        html_buffer = []
        html_open = False

        def escape(value):
            return html.escape(self._cell_to_text(value))

        def close_table():
            nonlocal table_headers, table_rows
            if not table_headers:
                return
            header_html = "".join(f"<th>{escape(h)}</th>" for h in table_headers)
            rows_html = "".join(
                "<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>"
                for row in table_rows
            )
            content_lines.append(
                f"<table class=\"table table-sm table-striped\"><thead><tr>{header_html}</tr></thead><tbody>{rows_html}</tbody></table>"
            )
            table_headers = None
            table_rows = []

        def open_notes():
            nonlocal notes_open
            if not notes_open:
                content_lines.append("<div class=\"notes-block\"><h4>Notes</h4><ul>")
                notes_open = True

        def close_notes():
            nonlocal notes_open
            if notes_open:
                content_lines.append("</ul></div>")
                notes_open = False

        def flush_code():
            nonlocal code_buffer
            if not code_buffer:
                return
            close_notes()
            code_html = "\n".join(code_buffer)
            content_lines.append(
                "<pre class=\"code-block\"><code class=\"language-python\">"
                + escape(code_html)
                + "</code></pre>"
            )
            code_buffer = []

        def open_html():
            nonlocal html_open
            if not html_open:
                html_open = True

        def flush_html():
            nonlocal html_buffer, html_open
            if not html_buffer:
                html_open = False
                return
            close_notes()
            flush_code()
            code_html = "\n".join(html_buffer)
            content_lines.append(
                "<pre class=\"code-block\"><code class=\"language-html\">"
                + escape(code_html)
                + "</code></pre>"
            )
            html_buffer = []
            html_open = False

        def flush_topic():
            nonlocal content_lines, topic_count, current_title, topic_order
            if not current_title:
                return
            close_table()
            flush_code()
            close_notes()
            flush_html()
            content = "\n".join(content_lines).strip() or escape(current_title)
            self._save_topic(category, current_title, content, order=topic_order)
            topic_count += 1
            content_lines = []

        for _, row in df.iterrows():
            if row.isna().all():
                continue

            heading = row.iloc[0] if len(row) > 0 else None
            bullet = row.iloc[1] if len(row) > 1 else None
            extra_cells = [self._cell_to_text(v) for v in row.iloc[2:] if pd.notna(v)]

            if pd.notna(heading):
                if current_title:
                    flush_topic()
                current_title = self._cell_to_text(heading)
                topic_order += 1
                content_lines.append(f"<h3 class=\"subheading\">{escape(current_title)}</h3>")

            if not current_title:
                continue

            if pd.notna(bullet):
                bullet_text = self._cell_to_text(bullet)
                if bullet_text.startswith("//"):
                    bullet_text = bullet_text.lstrip("/").strip()
                    if bullet_text:
                        open_notes()
                        content_lines.append(f"<li>{escape(bullet_text)}</li>")
                elif self._is_single_html_tag(bullet_text):
                    flush_code()
                    close_notes()
                    flush_html()
                    content_lines.append(f"<h4 class=\"tag-heading\">{escape(bullet_text)}</h4>")
                elif self._is_html_snippet(bullet_text):
                    open_html()
                    html_buffer.append(bullet_text)
                    if self._ends_html_block(bullet_text):
                        flush_html()
                elif self._is_code_line(bullet_text):
                    code_buffer.append(bullet_text)
                else:
                    flush_code()
                    close_notes()
                    flush_html()
                    content_lines.append(f"<ul><li>{escape(bullet_text)}</li></ul>")

            if extra_cells:
                flush_code()
                close_notes()
                flush_html()
                if table_headers is None:
                    table_headers = extra_cells
                else:
                    table_rows.append(extra_cells)
            elif table_headers and not extra_cells:
                close_table()
                flush_code()
                close_notes()
                flush_html()

        flush_topic()
        return topic_count

    def _save_topic(self, category, title, content, order=None):
        """Save or update a topic (idempotent via update_or_create)"""
        try:
            defaults = {"content": content}
            if order is not None:
                defaults["order"] = order
            topic, created = Topic.objects.update_or_create(
                category=category,
                title=title[:255],  # Title max length is 255
                defaults=defaults,
            )
            return topic
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"    Error saving topic: {str(e)}"))
            return None

    def _import_question_from_row(self, row):
        """Import a question from a CSV row"""
        try:
            category_name = row.get("category", "General").title()
            topic_name = row.get("topic", "Uncategorized")
            question_text = row.get("question", "")
            answer_text = row.get("answer", "")

            if not question_text:
                return

            # Get or create category
            category, _ = self._get_or_create_root_category(name=category_name)

            # Get or create topic
            topic, _ = Topic.objects.update_or_create(
                category=category,
                title=topic_name[:255],
                defaults={"content": f"Questions about {topic_name}"},
            )

            # Create question
            question, created = Question.objects.update_or_create(
                topic=topic,
                question_text=question_text[:500],
                defaults={"explanation": answer_text, "question_type": "text"},
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error importing question: {str(e)}"))

    def _import_note_from_row(self, row):
        """Import a note from a CSV row"""
        try:
            topic_name = row.get("topic", "General")
            content = row.get("content", "")
            note_type = row.get("type", "text")

            if not content:
                return

            # Get or create default category
            category, _ = self._get_or_create_root_category(name="Documentation")

            # Get or create topic
            topic, _ = Topic.objects.update_or_create(
                category=category,
                title=topic_name[:255],
                defaults={"content": f"Notes for {topic_name}"},
            )

            # Create note
            note, created = Note.objects.update_or_create(
                topic=topic,
                title=topic_name[:255],
                defaults={
                    "content": content,
                    "note_type": (
                        note_type
                        if note_type in ["text", "code", "warning", "tip", "example"]
                        else "text"
                    ),
                },
            )

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error importing note: {str(e)}"))

    def _get_or_create_root_category(self, name, description=None):
        """Return a root category, creating it if missing."""
        category = Category.objects.filter(name=name).first()
        if category:
            if description and not category.description:
                category.description = description
                category.save(update_fields=["description"])
            return category, False

        data = {"name": name}
        if description is not None:
            data["description"] = description
        category = Category.add_root(**data)
        return category, True

    def _cell_to_text(self, value):
        """Normalize XLSX cell values to clean strings."""
        if pd.isna(value):
            return ""
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value).strip()

    def _is_code_line(self, text):
        """Heuristic check for Python-like code lines."""
        if not text:
            return False
        stripped = text.strip()
        code_markers = (
            "def ",
            "class ",
            "import ",
            "from ",
            "self.",
            "print(",
            "=" ,
            "if ",
            "elif ",
            "else:",
            "for ",
            "while ",
            "return ",
        )
        if any(stripped.startswith(marker) for marker in code_markers):
            return True
        if stripped.endswith(":") and " " in stripped:
            return True
        if stripped.startswith("#"):
            return True
        return False

    def _is_html_snippet(self, text):
        if not text:
            return False
        stripped = text.strip()
        return "<" in stripped and ">" in stripped

    def _is_single_html_tag(self, text):
        if not text:
            return False
        stripped = text.strip()
        if not (stripped.startswith("<") and stripped.endswith(">")):
            return False
        if stripped.startswith("</") or "</" in stripped:
            return False
        return True

    def _ends_html_block(self, text):
        if not text:
            return False
        stripped = text.strip()
        return stripped.endswith("/>") or "</" in stripped
