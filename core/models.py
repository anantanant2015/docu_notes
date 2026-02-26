from django.db import models
from django.contrib.auth import get_user_model
from treebeard.mp_tree import MP_Node

User = get_user_model()


class Category(MP_Node):
    """
    Nested Category structure using Modified Preorder Traversal Tree (via django-treebeard).
    Allows hierarchical organization of learning content (MPPT Tree).
    Can be user-owned or system-wide default.
    """

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(
        max_length=50, blank=True, null=True, help_text="Icon class or emoji"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="categories",
        null=True,
        blank=True,
        help_text="Owner of the category. Null for system-wide defaults.",
    )
    is_default = models.BooleanField(
        default=False, help_text="Is this a system-wide default category?"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    node_order_by = ["name"]

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        prefix = "[Default] " if self.is_default else ""
        return f"{prefix}{self.name}"


class Topic(models.Model):
    """
    Core learning unit. Belongs to a Category and contains learning content.
    Can be linked to an imported document.
    """

    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="topics"
    )
    source_document = models.ForeignKey(
        "ImportedDocument",
        on_delete=models.SET_NULL,
        related_name="topics",
        null=True,
        blank=True,
        help_text="The source document this topic was imported from",
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    content = models.TextField(help_text="Main learning content for this topic")
    difficulty_level = models.CharField(
        max_length=20,
        choices=[
            ("beginner", "Beginner"),
            ("intermediate", "Intermediate"),
            ("advanced", "Advanced"),
        ],
        default="beginner",
    )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Topic"
        verbose_name_plural = "Topics"
        ordering = ["category", "order"]

    def __str__(self):
        return f"{self.category.name} - {self.title}"


class Note(models.Model):
    """
    Content blocks linked to Topics.
Allows for structured bullet points, code snippets, tips, etc.
    Can be user-created for personal annotations or system-generated.
    """

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="notes")
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notes",
        null=True,
        blank=True,
        help_text="User who created this note. Null for system-generated notes.",
    )
    title = models.CharField(max_length=255)
    content = models.TextField(
        help_text="Note content - can include code snippets, lists, etc."
    )
    note_type = models.CharField(
        max_length=20,
        choices=[
            ("text", "Text"),
            ("code", "Code Snippet"),
            ("warning", "Warning"),
            ("tip", "Tip"),
            ("example", "Example"),
        ],
        default="text",
    )
    section_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="ID of the content section this note references",
    )
    position = models.IntegerField(
        default=0, help_text="Position within the topic content"
    )
    is_shared = models.BooleanField(
        default=False, help_text="Is this note visible to others?"
    )
    parent_note = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="replies",
        null=True,
        blank=True,
        help_text="Parent note for threaded discussions",
    )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"
        ordering = ["topic", "position", "order"]

    def __str__(self):
        user_info = f" by {self.user.username}" if self.user else " (System)"
        return f"{self.topic.title} - {self.title}{user_info}"


class Question(models.Model):
    """
    Quiz questions linked to Topics.
    """

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="questions")
    question_text = models.TextField(help_text="The quiz question")
    question_type = models.CharField(
        max_length=20,
        choices=[
            ("single", "Single Choice"),
            ("multiple", "Multiple Choice"),
            ("text", "Text Answer"),
        ],
        default="single",
    )
    explanation = models.TextField(
        blank=True, null=True, help_text="Explanation shown after answering"
    )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Question"
        verbose_name_plural = "Questions"
        ordering = ["topic", "order"]

    def __str__(self):
        return f"Q{self.id}: {self.question_text[:50]}"


class Choice(models.Model):
    """
    Answer choices for Questions.
    """

    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="choices"
    )
    choice_text = models.TextField(help_text="The answer choice")
    is_correct = models.BooleanField(
        default=False, help_text="Is this the correct answer?"
    )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Choice"
        verbose_name_plural = "Choices"
        ordering = ["question", "order"]

    def __str__(self):
        return f"Choice for Q{self.question.id}: {self.choice_text[:50]}"


class UserProgress(models.Model):
    """
    Track user progress through topics and quiz results.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="progress")
    topic = models.ForeignKey(
        Topic, on_delete=models.CASCADE, related_name="user_progress"
    )
    is_completed = models.BooleanField(default=False)
    quiz_score = models.FloatField(
        null=True, blank=True, help_text="Quiz score as a percentage"
    )
    last_attempted = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "User Progress"
        verbose_name_plural = "User Progress"
        unique_together = ("user", "topic")
        ordering = ["-last_attempted"]

    def __str__(self):
        return f"{self.user.username} - {self.topic.title}"


class DocumentCollection(models.Model):
    """
    A collection of documents belonging to a user.
    System-wide default collections (like pynotes, cs253) have user=None.
    """

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="document_collections",
        null=True,
        blank=True,
        help_text="Owner of the collection. Null for system-wide defaults.",
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    is_default = models.BooleanField(
        default=False, help_text="Is this a system-wide default collection?"
    )
    icon = models.CharField(
        max_length=50, blank=True, null=True, help_text="Icon class or emoji"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Document Collection"
        verbose_name_plural = "Document Collections"
        ordering = ["-is_default", "name"]

    def __str__(self):
        if self.is_default:
            return f"[Default] {self.name}"
        return f"{self.user.username if self.user else 'System'} - {self.name}"


class ImportedDocument(models.Model):
    """
    Tracks documents imported by users or system defaults.
    """

    FILE_TYPE_CHOICES = [
        ("pdf", "PDF"),
        ("epub", "EPUB"),
        ("docx", "DOCX"),
        ("txt", "Text"),
        ("xlsx", "Excel"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    collection = models.ForeignKey(
        DocumentCollection,
        on_delete=models.CASCADE,
        related_name="documents",
        help_text="Collection this document belongs to",
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="imported_documents",
        null=True,
        blank=True,
        help_text="User who imported this document. Null for system defaults.",
    )
    title = models.CharField(max_length=500)
    file_path = models.CharField(max_length=500, help_text="Path to the uploaded file")
    file_type = models.CharField(max_length=10, choices=FILE_TYPE_CHOICES)
    file_size = models.IntegerField(help_text="File size in bytes")
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="pending"
    )
    is_public = models.BooleanField(
        default=False,
        help_text="Whether this document is publicly visible to authenticated users.",
    )
    error_message = models.TextField(
        blank=True, null=True, help_text="Error message if processing failed"
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata (pages, author, etc.)",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Imported Document"
        verbose_name_plural = "Imported Documents"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.file_type.upper()})"


class DocumentShare(models.Model):
    """
    Explicit sharing relationship between users for imported documents.
    """

    document = models.ForeignKey(
        ImportedDocument,
        on_delete=models.CASCADE,
        related_name="shares",
    )
    shared_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="document_shares_sent",
    )
    shared_with = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="document_shares_received",
    )
    can_edit = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Document Share"
        verbose_name_plural = "Document Shares"
        unique_together = ("document", "shared_with")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.document.title} shared with {self.shared_with.username}"

