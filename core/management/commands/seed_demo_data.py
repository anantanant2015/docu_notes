from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db.utils import OperationalError, ProgrammingError

from core.models import (
    Category,
    Choice,
    DocumentCollection,
    DocumentShare,
    ImportedDocument,
    Note,
    Question,
    Topic,
)
from core.parsers import ParserFactory


class Command(BaseCommand):
    help = "Seed deterministic demo data for Selenium playback and feature demos"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Clear existing demo entities before seeding",
        )
        parser.add_argument(
            "--pdf",
            type=str,
            default="temp/docs/Python_Succinctly.pdf",
            help="Path to the demo PDF source file",
        )

    def handle(self, *args, **options):
        User = get_user_model()

        if options.get("reset"):
            self.stdout.write(self.style.WARNING("Resetting existing demo data..."))
            try:
                DocumentShare.objects.filter(document__title__icontains="[DEMO]").delete()
                ImportedDocument.objects.filter(title__icontains="[DEMO]").delete()
                DocumentCollection.objects.filter(name__icontains="[DEMO]").delete()
                Note.objects.filter(title__icontains="[DEMO]").delete()
                Question.objects.filter(question_text__icontains="[DEMO]").delete()
                Topic.objects.filter(title__icontains="[DEMO]").delete()
                Category.objects.filter(name__icontains="[DEMO]").delete()
            except (OperationalError, ProgrammingError):
                self.stdout.write(
                    self.style.WARNING(
                        "Some tables are unavailable yet. Run migrations before full demo reset."
                    )
                )

        demo_user = self._upsert_user(
            username="demo_user",
            email="demo_user@example.com",
            password="DemoPass123!",
            first_name="Demo",
            last_name="User",
        )
        collaborator = self._upsert_user(
            username="demo_collaborator",
            email="demo_collaborator@example.com",
            password="DemoPass123!",
            first_name="Demo",
            last_name="Collaborator",
        )

        default_collection, _ = DocumentCollection.objects.get_or_create(
            user=None,
            name="[DEMO] Default Imports",
            defaults={
                "description": "System-wide demo collection",
                "is_default": True,
            },
        )

        my_collection, _ = DocumentCollection.objects.get_or_create(
            user=demo_user,
            name="[DEMO] My Imports",
            defaults={
                "description": "Demo user import collection",
                "is_default": False,
            },
        )

        source_pdf = Path(options["pdf"])
        if not source_pdf.exists():
            fallback = Path("temp/docs/Python_Succintly.pdf")
            if fallback.exists():
                source_pdf = fallback

        if not source_pdf.exists():
            raise FileNotFoundError(
                "Demo PDF not found. Expected temp/docs/Python_Succinctly.pdf or temp/docs/Python_Succintly.pdf"
            )

        parser = ParserFactory().get_parser(".pdf")
        sections = parser.parse(source_pdf)
        if not sections:
            sections = [
                type("Section", (), {"title": "[DEMO] Python Basics", "content": "Demo PDF parsed no sections."})
            ]

        imported_document, _ = ImportedDocument.objects.update_or_create(
            collection=my_collection,
            user=demo_user,
            title="[DEMO] Python Succinctly",
            defaults={
                "file_path": str(source_pdf),
                "file_type": "pdf",
                "file_size": source_pdf.stat().st_size,
                "status": "completed",
                "is_public": True,
                "metadata": {
                    "source": source_pdf.name,
                    "sections": min(10, len(sections)),
                },
            },
        )

        default_document, _ = ImportedDocument.objects.update_or_create(
            collection=default_collection,
            user=None,
            title="[DEMO] Default Python Reference",
            defaults={
                "file_path": str(source_pdf),
                "file_type": "pdf",
                "file_size": source_pdf.stat().st_size,
                "status": "completed",
                "is_public": True,
                "metadata": {"source": source_pdf.name, "default": True},
            },
        )

        category = Category.objects.filter(name="[DEMO] Python Succinctly", user=demo_user).first()
        if not category:
            category = Category.add_root(
                name="[DEMO] Python Succinctly",
                description="Demo category imported from Python_Succinctly.pdf",
                user=demo_user,
                is_default=False,
            )

        for idx, section in enumerate(sections[:10], start=1):
            Topic.objects.update_or_create(
                category=category,
                source_document=imported_document,
                title=f"[DEMO] {section.title[:230]}",
                defaults={
                    "content": section.content,
                    "description": "Demo topic seeded for Selenium playback",
                    "difficulty_level": "beginner",
                    "order": idx,
                },
            )

        first_topic = Topic.objects.filter(category=category).order_by("order").first()
        if first_topic:
            Note.objects.update_or_create(
                topic=first_topic,
                user=demo_user,
                title="[DEMO] Quick Tip",
                defaults={
                    "content": "Use descriptive variable names for readability.",
                    "note_type": "tip",
                    "position": 1,
                    "is_shared": True,
                    "order": 1,
                },
            )
            Note.objects.update_or_create(
                topic=first_topic,
                user=demo_user,
                title="[DEMO] Code Snippet",
                defaults={
                    "content": "def greet(name):\n    return f'Hello {name}'",
                    "note_type": "code",
                    "position": 2,
                    "is_shared": True,
                    "order": 2,
                },
            )

            question, _ = Question.objects.update_or_create(
                topic=first_topic,
                question_text="[DEMO] What is a Python function primarily used for?",
                defaults={
                    "question_type": "single",
                    "explanation": "Functions encapsulate reusable logic.",
                    "order": 1,
                },
            )
            Choice.objects.update_or_create(
                question=question,
                choice_text="Encapsulating reusable logic",
                defaults={"is_correct": True, "order": 1},
            )
            Choice.objects.update_or_create(
                question=question,
                choice_text="Rendering HTML directly",
                defaults={"is_correct": False, "order": 2},
            )

        DocumentShare.objects.update_or_create(
            document=imported_document,
            shared_with=collaborator,
            defaults={"shared_by": demo_user, "can_edit": True},
        )

        self.stdout.write(self.style.SUCCESS("✅ Demo data seeded successfully"))
        self.stdout.write("Users: demo_user / DemoPass123!, demo_collaborator / DemoPass123!")
        self.stdout.write(f"Demo PDF source: {source_pdf}")

    def _upsert_user(self, username, email, password, first_name, last_name):
        User = get_user_model()
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "is_active": True,
                "email_verified": True,
            },
        )
        if created:
            user.set_password(password)
            user.save()
        else:
            updated = False
            if user.email != email:
                user.email = email
                updated = True
            if not user.email_verified:
                user.email_verified = True
                updated = True
            if not user.is_active:
                user.is_active = True
                updated = True
            if updated:
                user.save(update_fields=["email", "email_verified", "is_active", "updated_at"])
            user.set_password(password)
            user.save(update_fields=["password"])
        return user
