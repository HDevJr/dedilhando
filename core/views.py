from django.views.generic import TemplateView, ListView, DetailView
from academy.models import Lesson, Exercise
from blog.models import Post
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from django.views.decorators.clickjacking import xframe_options_sameorigin

class HomeView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["intro_video_url"] = "https://www.youtube.com/watch?v=FjHGZj2IjBk&list=RDFjHGZj2IjBk&start_radio=1"
        return context

class LessonsListView(LoginRequiredMixin, ListView):
    model = Lesson
    template_name = "lessons_list.html"
    context_object_name = "lessons"

    def get_queryset(self):
        qs = super().get_queryset().filter(is_published=True)
        level = self.request.GET.get("level")
        return qs.filter(level=level) if level else qs

class LessonDetailView(LoginRequiredMixin, DetailView):
    model = Lesson
    template_name = "lesson_detail.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"

class ExercisesListView(LoginRequiredMixin, ListView):
    model = Exercise
    template_name = "exercises_list.html"
    context_object_name = "exercises"

    def get_queryset(self):
        qs = super().get_queryset().filter(is_published=True)
        level = self.request.GET.get("level")
        return qs.filter(level=level) if level else qs

class BlogListView(ListView):
    model = Post
    template_name = "blog_list.html"
    context_object_name = "posts"

class BlogDetailView(DetailView):
    model = Post
    template_name = "blog_detail.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"

class AdvertiseView(TemplateView):
    template_name = "advertise.html"

@method_decorator(xframe_options_sameorigin, name="dispatch")
class CheckoutOverlayView(TemplateView):
    template_name = "checkout.html"
