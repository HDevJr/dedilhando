from django.views.generic import ListView
from academy.models import Lesson

class LessonsListView(ListView):
    model = Lesson
    template_name = "lessons_list.html"
    context_object_name = "lessons"

    def get_queryset(self):
        qs = super().get_queryset().filter(is_published=True)
        level = self.request.GET.get("level")

        if level == "iniciante":
            qs = qs.filter(level="iniciante").order_by("order", "id")[:10]
        elif level == "intermediario":
            qs = qs.filter(level="intermediario").order_by("order", "id")[:5]
        elif level == "avancado":
            qs = qs.filter(level="avancado").order_by("order", "id")[:5]
        else:
            qs = qs.order_by("order", "id")

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        level = self.request.GET.get("level")
        ctx["level"] = level

        lessons = ctx.get("lessons")
        current = lessons[0] if lessons else None
        ctx["current_lesson"] = current
        return ctx
