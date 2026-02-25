from django.contrib import admin
from treebeard.admin import TreeAdmin
from treebeard.forms import movenodeform_factory

from .models import Category, Topic, Note, Question, Choice, UserProgress


@admin.register(Category)
class CategoryAdmin(TreeAdmin):
    """Admin for hierarchical Category model using django-treebeard"""
    form = movenodeform_factory(Category)
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    """Admin for Topic model"""
    list_display = ('title', 'category', 'difficulty_level', 'order', 'created_at')
    list_filter = ('category', 'difficulty_level', 'created_at')
    search_fields = ('title', 'description', 'content')
    ordering = ('category', 'order')
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'category', 'difficulty_level')
        }),
        ('Content', {
            'fields': ('description', 'content'),
            'classes': ('wide',)
        }),
        ('Ordering', {
            'fields': ('order',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    """Admin for Note model"""
    list_display = ('title', 'topic', 'note_type', 'order', 'created_at')
    list_filter = ('topic', 'note_type', 'created_at')
    search_fields = ('title', 'content')
    ordering = ('topic', 'order')
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'topic', 'note_type')
        }),
        ('Content', {
            'fields': ('content',),
            'classes': ('wide',)
        }),
        ('Ordering', {
            'fields': ('order',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at',)


class ChoiceInline(admin.TabularInline):
    """Inline admin for Choice model"""
    model = Choice
    extra = 1
    fields = ('choice_text', 'is_correct', 'order')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Admin for Question model"""
    list_display = ('question_text', 'topic', 'question_type', 'order', 'created_at')
    list_filter = ('topic', 'question_type', 'created_at')
    search_fields = ('question_text',)
    ordering = ('topic', 'order')
    inlines = [ChoiceInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('topic', 'question_type', 'order')
        }),
        ('Question', {
            'fields': ('question_text',),
            'classes': ('wide',)
        }),
        ('Explanation', {
            'fields': ('explanation',),
            'classes': ('wide',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at',)


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    """Admin for Choice model"""
    list_display = ('choice_text', 'question', 'is_correct', 'order')
    list_filter = ('question', 'is_correct')
    search_fields = ('choice_text',)
    ordering = ('question', 'order')


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    """Admin for UserProgress model"""
    list_display = ('user', 'topic', 'is_completed', 'quiz_score', 'last_attempted')
    list_filter = ('user', 'topic', 'is_completed', 'last_attempted')
    search_fields = ('user__username', 'topic__title')
    ordering = ('-last_attempted',)
    readonly_fields = ('created_at', 'last_attempted')
    fieldsets = (
        ('User & Topic', {
            'fields': ('user', 'topic')
        }),
        ('Progress', {
            'fields': ('is_completed', 'quiz_score')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'last_attempted'),
            'classes': ('collapse',)
        }),
    )
