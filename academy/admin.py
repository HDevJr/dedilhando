from django.contrib import admin
from .models import Lesson, Exercise

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "order", "is_published")
    list_filter = ("level", "is_published")
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}

@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "order", "is_published")
    list_filter = ("level", "is_published")
    search_fields = ("title", "question")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (None, {"fields": ("title", "slug", "level", "order", "is_published", "related_lesson")}),
        ("Questão", {"fields": ("question", "choices", "correct_index", "explanation")}),
    )
