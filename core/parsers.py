"""
Document parser factory and parser implementations.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

import fitz


@dataclass
class ParsedSection:
    title: str
    content: str


class BaseDocumentParser:
    supported_extensions: tuple[str, ...] = ()

    def parse(self, file_path: Path) -> list[ParsedSection]:
        raise NotImplementedError


class TextDocumentParser(BaseDocumentParser):
    supported_extensions = (".txt", ".md")

    def parse(self, file_path: Path) -> list[ParsedSection]:
        content = file_path.read_text(encoding="utf-8")
        sections: list[ParsedSection] = []

        for raw_section in content.split("\n\n"):
            section = raw_section.strip()
            if not section:
                continue
            lines = section.splitlines()
            title = lines[0][:100].strip() or file_path.stem.replace("_", " ").title()
            sections.append(ParsedSection(title=title, content=section))

        return sections


class PDFDocumentParser(BaseDocumentParser):
    supported_extensions = (".pdf",)

    def parse(self, file_path: Path) -> list[ParsedSection]:
        sections: list[ParsedSection] = []
        current_section = ""
        section_content: list[str] = []
        page_fallback_content: list[str] = []

        with fitz.open(file_path) as document:
            for page_index, page in enumerate(document, start=1):
                lines = page.get_text().split("\n")
                page_lines: list[str] = []
                for line in lines:
                    cleaned_line = line.strip()
                    if not cleaned_line:
                        continue

                    page_lines.append(cleaned_line)

                    heading_like = (
                        3 < len(cleaned_line) < 120
                        and (
                            cleaned_line.isupper()
                            or bool(re.match(r"^\d+(\.\d+)*\s+", cleaned_line))
                            or bool(re.match(r"^(chapter|section)\s+\d+", cleaned_line.lower()))
                        )
                    )

                    if heading_like:
                        if current_section and section_content:
                            sections.append(
                                ParsedSection(
                                    title=current_section,
                                    content="\n".join(section_content),
                                )
                            )
                            section_content = []
                        current_section = cleaned_line
                    elif current_section:
                        section_content.append(cleaned_line)

                if page_lines:
                    page_fallback_content.append(
                        f"[Page {page_index}]\n" + "\n".join(page_lines)
                    )

        if current_section and section_content:
            sections.append(
                ParsedSection(title=current_section, content="\n".join(section_content))
            )

        if not sections and page_fallback_content:
            for page_index, page_content in enumerate(page_fallback_content, start=1):
                sections.append(
                    ParsedSection(
                        title=f"Page {page_index}",
                        content=page_content,
                    )
                )

        return sections


class DOCXDocumentParser(BaseDocumentParser):
    supported_extensions = (".docx",)

    def parse(self, file_path: Path) -> list[ParsedSection]:
        from docx import Document

        document = Document(file_path)
        paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]

        if not paragraphs:
            return []

        sections: list[ParsedSection] = []
        current_title = paragraphs[0][:100]
        current_content: list[str] = []

        for paragraph in paragraphs:
            is_heading = len(paragraph) < 100 and paragraph == paragraph.upper()
            if is_heading and current_content:
                sections.append(
                    ParsedSection(title=current_title, content="\n".join(current_content))
                )
                current_title = paragraph[:100]
                current_content = []
            else:
                current_content.append(paragraph)

        if current_content:
            sections.append(
                ParsedSection(title=current_title, content="\n".join(current_content))
            )

        return sections


class EPUBDocumentParser(BaseDocumentParser):
    supported_extensions = (".epub",)

    def parse(self, file_path: Path) -> list[ParsedSection]:
        from bs4 import BeautifulSoup
        from ebooklib import epub

        book = epub.read_epub(str(file_path))
        sections: list[ParsedSection] = []

        for item in book.get_items():
            if item.get_type() != 9:
                continue

            soup = BeautifulSoup(item.get_content(), "html.parser")
            title_tag = soup.find(["h1", "h2", "title"])
            title = (
                title_tag.get_text(strip=True)
                if title_tag
                else Path(item.get_name()).stem.replace("_", " ").title()
            )
            content = soup.get_text("\n", strip=True)
            if content:
                sections.append(ParsedSection(title=title[:100], content=content))

        return sections


class ParserFactory:
    def __init__(self):
        self._parsers: dict[str, BaseDocumentParser] = {}
        self._register_default_parsers()

    def _register_default_parsers(self):
        for parser_class in (
            TextDocumentParser,
            PDFDocumentParser,
            DOCXDocumentParser,
            EPUBDocumentParser,
        ):
            parser = parser_class()
            for extension in parser.supported_extensions:
                self._parsers[extension] = parser

    def get_parser(self, extension: str) -> BaseDocumentParser:
        normalized_extension = extension.lower()
        if normalized_extension not in self._parsers:
            raise ValueError(f"No parser registered for extension: {normalized_extension}")
        return self._parsers[normalized_extension]
