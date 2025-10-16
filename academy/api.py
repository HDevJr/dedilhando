from rest_framework import viewsets, filters
from .models import Lesson, Exercise
from .serializers import LessonSerializer, ExerciseSerializer

class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.filter(is_published=True)
    serializer_class = LessonSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["title", "description", "level"]

class ExerciseViewSet(viewsets.ModelViewSet):
    queryset = Exercise.objects.filter(is_published=True)
    serializer_class = ExerciseSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["title", "level", "type"]
