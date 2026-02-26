from django.contrib import admin
from treebeard.admin import TreeAdmin
from treebeard.forms import movenodeform_factory

from .models import (
    Category,
    Topic,
    Note,
    Question,
    Choice,
    UserProgress,
    DocumentCollection,
    ImportedDocument,
    DocumentShare,
)


@admin.register(Category)
class CategoryAdmin(TreeAdmin):
    """Admin for hierarchical Category model using django-treebeard"""

    form = movenodeform_factory(Category)
    list_display = ("name", "user", "is_default", "description")
    list_filter = ("is_default", "user")
    search_fields = ("name", "description")


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    """Admin for Topic model"""

    list_display = (
        "title",
        "category",
        "source_document",
        "difficulty_level",
        "order",
        "created_at",
    )
    list_filter = ("category", "difficulty_level", "source_document", "created_at")
    search_fields = ("title", "description", "content")
    ordering = ("category", "order")
    fieldsets = (
        (
            "Basic Information",
            {"fields": ("title", "category", "source_document", "difficulty_level")},
        ),
        ("Content", {"fields": ("description", "content"), "classes": ("wide",)}),
        ("Ordering", {"fields": ("order",)}),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )
    readonly_fields = ("created_at", "updated_at")


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    """Admin for Note model"""

    list_display = (
        "title",
        "topic",
        "user",
        "note_type",
        "position",
        "is_shared",
        "created_at",
    )
    list_filter = ("topic", "user", "note_type", "is_shared", "created_at")
    search_fields = ("title", "content", "user__username")
    ordering = ("topic", "position", "order")
    fieldsets = (
        ("Basic Information", {"fields": ("title", "topic", "user", "note_type")}),
        ("Content", {"fields": ("content",), "classes": ("wide",)}),
        (
            "Positioning",
            {"fields": ("section_id", "position", "order", "parent_note")},
        ),
        ("Sharing", {"fields": ("is_shared",)}),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )
    readonly_fields = ("created_at", "updated_at")


class ChoiceInline(admin.TabularInline):
    """Inline admin for Choice model"""

    model = Choice
    extra = 1
    fields = ("choice_text", "is_correct", "order")


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Admin for Question model"""

    list_display = ("question_text", "topic", "question_type", "order", "created_at")
    list_filter = ("topic", "question_type", "created_at")
    search_fields = ("question_text",)
    ordering = ("topic", "order")
    inlines = [ChoiceInline]
    fieldsets = (
        ("Basic Information", {"fields": ("topic", "question_type", "order")}),
        ("Question", {"fields": ("question_text",), "classes": ("wide",)}),
        ("Explanation", {"fields": ("explanation",), "classes": ("wide",)}),
        ("Timestamps", {"fields": ("created_at",), "classes": ("collapse",)}),
    )
    readonly_fields = ("created_at",)


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    """Admin for Choice model"""

    list_display = ("choice_text", "question", "is_correct", "order")
    list_filter = ("question", "is_correct")
    search_fields = ("choice_text",)
    ordering = ("question", "order")


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    """Admin for UserProgress model"""

    list_display = ("user", "topic", "is_completed", "quiz_score", "last_attempted")
    list_filter = ("user", "topic", "is_completed", "last_attempted")
    search_fields = ("user__username", "topic__title")
    ordering = ("-last_attempted",)
    readonly_fields = ("created_at", "last_attempted")
    fieldsets = (
        ("User & Topic", {"fields": ("user", "topic")}),
        ("Progress", {"fields": ("is_completed", "quiz_score")}),
        (
            "Timestamps",
            {"fields": ("created_at", "last_attempted"), "classes": ("collapse",)},
        ),
    )


@admin.register(DocumentCollection)
class DocumentCollectionAdmin(admin.ModelAdmin):
    """Admin for DocumentCollection model"""

    list_display = ("name", "user", "is_default", "created_at")
    list_filter = ("is_default", "created_at")
    search_fields = ("name", "description", "user__username")
    ordering = ("-is_default", "name")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Basic Information", {"fields": ("name", "description", "icon")}),
        ("Ownership", {"fields": ("user", "is_default")}),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )


@admin.register(ImportedDocument)
class ImportedDocumentAdmin(admin.ModelAdmin):
    """Admin for ImportedDocument model"""

    list_display = (
        "title",
        "file_type",
        "collection",
        "user",
        "is_public",
        "status",
        "file_size_kb",
        "created_at",
    )
    list_filter = ("file_type", "status", "is_public", "collection", "created_at")
    search_fields = ("title", "user__username", "collection__name")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at", "file_size_kb")
    fieldsets = (
        ("Basic Information", {"fields": ("title", "collection", "user")}),
        ("File Information", {"fields": ("file_path", "file_type", "file_size_kb")}),
        ("Status", {"fields": ("status", "is_public", "error_message")}),
        ("Metadata", {"fields": ("metadata",), "classes": ("wide",)}),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )

    def file_size_kb(self, obj):
        """Display file size in KB"""
        return f"{obj.file_size / 1024:.2f} KB" if obj.file_size else "0 KB"

    file_size_kb.short_description = "File Size"


@admin.register(DocumentShare)
class DocumentShareAdmin(admin.ModelAdmin):
    """Admin for DocumentShare model"""

    list_display = ("document", "shared_by", "shared_with", "can_edit", "created_at")
    list_filter = ("can_edit", "created_at")
    search_fields = ("document__title", "shared_by__username", "shared_with__username")
    ordering = ("-created_at",)

