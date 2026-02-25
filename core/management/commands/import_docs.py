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
import fitz  # PyMuPDF
import pandas as pd

from core.models import Category, Topic, Note, Question, Choice


class Command(BaseCommand):
    help = 'Import learning content from PDF, CSV, and text files in temp/docs/'

    def add_arguments(self, parser):
        parser.add_argument(
            '--source',
            type=str,
            default='temp/docs',
            help='Source directory for import (default: temp/docs)',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before import',
        )

    def handle(self, *args, **options):
        source_dir = Path(options['source'])

        if not source_dir.exists():
            self.stdout.write(
                self.style.ERROR(f'Source directory not found: {source_dir}')
            )
            return

        if options['clear']:
            self.stdout.write(self.style.WARNING('Clearing existing data...'))
            Category.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('✓ Data cleared'))

        self.stdout.write(self.style.SUCCESS('🚀 Starting data import...'))

        # Import CSV files (Q&A and Notes)
        self.import_csv_files(source_dir)

        # Import PDF files
        self.import_pdf_files(source_dir)

        # Import text/markdown files
        self.import_text_files(source_dir)

        self.stdout.write(
            self.style.SUCCESS('✅ Import completed successfully!')
        )

    def import_csv_files(self, source_dir):
        """Import Q&A and notes from CSV files"""
        csv_files = list(source_dir.glob('*.csv'))
        
        if not csv_files:
            self.stdout.write(self.style.WARNING('⚠️  No CSV files found'))
            return

        self.stdout.write(self.style.WARNING('\n📄 Processing CSV files...'))

        for csv_file in csv_files:
            self.stdout.write(f'  Processing: {csv_file.name}')
            
            try:
                # Try reading with pandas first
                df = pd.read_csv(csv_file)
                
                for idx, row in df.iterrows():
                    # Determine if this is a Q&A or note based on columns
                    if 'question' in df.columns and 'answer' in df.columns:
                        self._import_question_from_row(dict(row))
                    elif 'topic' in df.columns and 'content' in df.columns:
                        self._import_note_from_row(dict(row))
                
                self.stdout.write(
                    self.style.SUCCESS(f'  ✓ {csv_file.name}: {len(df)} rows imported')
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(
                        f'  ✗ Error processing {csv_file.name}: {str(e)}'
                    )
                )

    def import_pdf_files(self, source_dir):
        """Extract text and structure from PDF files"""
        pdf_files = list(source_dir.glob('*.pdf'))
        
        if not pdf_files:
            self.stdout.write(self.style.WARNING('⚠️  No PDF files found'))
            return

        self.stdout.write(self.style.WARNING('\n📕 Processing PDF files...'))

        for pdf_file in pdf_files:
            self.stdout.write(f'  Processing: {pdf_file.name}')
            
            try:
                doc = fitz.open(pdf_file)
                
                # Create category from PDF filename
                category_name = pdf_file.stem.replace('_', ' ').title()
                category, created = Category.add_root(
                    name=category_name,
                    description=f'Content extracted from {pdf_file.name}'
                )
                status = '(new)' if created else '(existing)'
                
                topic_count = 0
                current_section = ""
                section_content = []
                
                # Extract text from all pages
                for page_num, page in enumerate(doc):
                    text = page.get_text()
                    lines = text.split('\n')
                    
                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue
                        
                        # Heuristic: lines > 20 chars and < 100 chars might be headers
                        if 20 < len(line) < 100 and line.isupper():
                            # Save previous section if exists
                            if current_section and section_content:
                                self._save_topic(
                                    category,
                                    current_section,
                                    '\n'.join(section_content)
                                )
                                topic_count += 1
                                section_content = []
                            current_section = line
                        elif current_section:
                            section_content.append(line)
                
                # Save final section
                if current_section and section_content:
                    self._save_topic(
                        category,
                        current_section,
                        '\n'.join(section_content)
                    )
                    topic_count += 1
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'  ✓ {pdf_file.name} {status}: '
                        f'{topic_count} topics extracted'
                    )
                )
                doc.close()
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(
                        f'  ✗ Error processing {pdf_file.name}: {str(e)}'
                    )
                )

    def import_text_files(self, source_dir):
        """Import markdown and text files"""
        text_files = list(source_dir.glob('*.txt')) + list(source_dir.glob('*.md'))
        
        if not text_files:
            self.stdout.write(self.style.WARNING('⚠️  No text/markdown files found'))
            return

        self.stdout.write(self.style.WARNING('\n📝 Processing text/markdown files...'))

        for text_file in text_files:
            self.stdout.write(f'  Processing: {text_file.name}')
            
            try:
                with open(text_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Create category from filename
                category_name = text_file.stem.replace('_', ' ').title()
                category, created = Category.add_root(
                    name=category_name,
                    description=f'Content from {text_file.name}'
                )
                status = '(new)' if created else '(existing)'
                
                # Split content into topics by double newlines
                sections = content.split('\n\n')
                topic_count = 0
                
                for section in sections[:50]:  # Limit to 50 topics per file
                    if section.strip():
                        lines = section.split('\n')
                        title = lines[0][:100]  # First line as title
                        
                        if len(title) > 3:  # Only if title is meaningful
                            self._save_topic(category, title, section)
                            topic_count += 1
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'  ✓ {text_file.name} {status}: '
                        f'{topic_count} topics imported'
                    )
                )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(
                        f'  ✗ Error processing {text_file.name}: {str(e)}'
                    )
                )

    def _save_topic(self, category, title, content):
        """Save or update a topic (idempotent via update_or_create)"""
        try:
            topic, created = Topic.objects.update_or_create(
                category=category,
                title=title[:255],  # Title max length is 255
                defaults={'content': content}
            )
            return topic
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'    Error saving topic: {str(e)}')
            )
            return None

    def _import_question_from_row(self, row):
        """Import a question from a CSV row"""
        try:
            category_name = row.get('category', 'General').title()
            topic_name = row.get('topic', 'Uncategorized')
            question_text = row.get('question', '')
            answer_text = row.get('answer', '')
            
            if not question_text:
                return
            
            # Get or create category
            category, _ = Category.add_root(name=category_name)
            
            # Get or create topic
            topic, _ = Topic.objects.update_or_create(
                category=category,
                title=topic_name[:255],
                defaults={'content': f'Questions about {topic_name}'}
            )
            
            # Create question
            question, created = Question.objects.update_or_create(
                topic=topic,
                question_text=question_text[:500],
                defaults={
                    'explanation': answer_text,
                    'question_type': 'text'
                }
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error importing question: {str(e)}')
            )

    def _import_note_from_row(self, row):
        """Import a note from a CSV row"""
        try:
            topic_name = row.get('topic', 'General')
            content = row.get('content', '')
            note_type = row.get('type', 'text')
            
            if not content:
                return
            
            # Get or create default category
            category, _ = Category.add_root(name='Documentation')
            
            # Get or create topic
            topic, _ = Topic.objects.update_or_create(
                category=category,
                title=topic_name[:255],
                defaults={'content': f'Notes for {topic_name}'}
            )
            
            # Create note
            note, created = Note.objects.update_or_create(
                topic=topic,
                title=topic_name[:255],
                defaults={
                    'content': content,
                    'note_type': note_type if note_type in ['text', 'code', 'warning', 'tip', 'example'] else 'text'
                }
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error importing note: {str(e)}')
            )
