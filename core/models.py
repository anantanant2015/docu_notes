from django.db import models
from django.contrib.auth import get_user_model
from treebeard.mp_tree import MP_Node

User = get_user_model()


class Category(MP_Node):
    """
    Nested Category structure using Modified Preorder Traversal Tree (via django-treebeard).
    Allows hierarchical organization of learning content (MPPT Tree).
    """
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Icon class or emoji"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    node_order_by = ['name']

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Topic(models.Model):
    """
    Core learning unit. Belongs to a Category and contains learning content.
    """
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="topics"
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    content = models.TextField(help_text="Main learning content for this topic")
    difficulty_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced')
        ],
        default='beginner'
    )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Topic"
        verbose_name_plural = "Topics"
        ordering = ['category', 'order']

    def __str__(self):
        return f"{self.category.name} - {self.title}"


class Note(models.Model):
    """
    Content blocks linked to Topics.
    Allows for structured bullet points, code snippets, tips, etc.
    """
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="notes")
    title = models.CharField(max_length=255)
    content = models.TextField(
        help_text="Note content - can include code snippets, lists, etc."
    )
    note_type = models.CharField(
        max_length=20,
        choices=[
            ('text', 'Text'),
            ('code', 'Code Snippet'),
            ('warning', 'Warning'),
            ('tip', 'Tip'),
            ('example', 'Example')
        ],
        default='text'
    )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"
        ordering = ['topic', 'order']

    def __str__(self):
        return f"{self.topic.title} - {self.title}"


class Question(models.Model):
    """
    Quiz questions linked to Topics.
    """
    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        related_name="questions"
    )
    question_text = models.TextField(help_text="The quiz question")
    question_type = models.CharField(
        max_length=20,
        choices=[
            ('single', 'Single Choice'),
            ('multiple', 'Multiple Choice'),
            ('text', 'Text Answer')
        ],
        default='single'
    )
    explanation = models.TextField(
        blank=True,
        null=True,
        help_text="Explanation shown after answering"
    )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Question"
        verbose_name_plural = "Questions"
        ordering = ['topic', 'order']

    def __str__(self):
        return f"Q{self.id}: {self.question_text[:50]}"


class Choice(models.Model):
    """
    Answer choices for Questions.
    """
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="choices"
    )
    choice_text = models.TextField(help_text="The answer choice")
    is_correct = models.BooleanField(
        default=False,
        help_text="Is this the correct answer?"
    )
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Choice"
        verbose_name_plural = "Choices"
        ordering = ['question', 'order']

    def __str__(self):
        return f"Choice for Q{self.question.id}: {self.choice_text[:50]}"


class UserProgress(models.Model):
    """
    Track user progress through topics and quiz results.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="progress"
    )
    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        related_name="user_progress"
    )
    is_completed = models.BooleanField(default=False)
    quiz_score = models.FloatField(
        null=True,
        blank=True,
        help_text="Quiz score as a percentage"
    )
    last_attempted = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "User Progress"
        verbose_name_plural = "User Progress"
        unique_together = ('user', 'topic')
        ordering = ['-last_attempted']

    def __str__(self):
        return f"{self.user.username} - {self.topic.title}"
