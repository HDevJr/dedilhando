from django.db import models

class Lesson(models.Model):
    LEVEL_CHOICES = [
        ("iniciante", "Iniciante"),
        ("intermediario", "Intermediário"),
        ("avancado", "Avançado"),
    ]
    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, db_index=True)
    description = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["level", "order", "title"]

    def __str__(self):
        return f"{self.get_level_display()} • {self.title}"


class Exercise(models.Model):
    level = models.CharField(max_length=20, choices=Lesson.LEVEL_CHOICES, db_index=True)
    title = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    question = models.TextField(help_text="Enunciado mostrado ao aluno.")
    choices = models.JSONField(
        help_text="Lista de alternativas em ordem (ex.: [\"Em\", \"C\", \"G\", \"D\", \"Am\"])."
    )
    correct_index = models.PositiveSmallIntegerField(default=0)
    explanation = models.TextField(blank=True)

    related_lesson = models.ForeignKey(
        Lesson, null=True, blank=True, on_delete=models.SET_NULL, related_name="exercises"
    )

    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["level", "order", "title"]

    def __str__(self):
        return self.title
    
    def choice_count(self) -> int:
        return len(self.choices or [])
