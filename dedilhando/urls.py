from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from core.views import (HomeView, LessonsListView, LessonDetailView,
                        ExercisesListView, BlogListView, BlogDetailView,
                        AdvertiseView)

from rest_framework.routers import DefaultRouter
from academy.api import LessonViewSet, ExerciseViewSet
from blog.api import PostViewSet
from ads.api import AdSpotViewSet
from users.views import SignupView
from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView
from checkout.views import create_order, order_status, mp_webhook, download_pdf, CheckoutView
from django.urls import path

router = DefaultRouter()
router.register(r"lessons", LessonViewSet, basename="lesson")
router.register(r"exercises", ExerciseViewSet, basename="exercise")
router.register(r"posts", PostViewSet, basename="post")
router.register(r"adspots", AdSpotViewSet, basename="adspot")

from checkout import views as checkout_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("", HomeView.as_view(), name="home"),
    path("aulas/", LessonsListView.as_view(), name="lessons"),
    path("aulas/<slug:slug>/", LessonDetailView.as_view(), name="lesson_detail"),
    path("exercicios/", ExercisesListView.as_view(), name="exercises"),
    path("blog/", BlogListView.as_view(), name="blog_list"),
    path("blog/<slug:slug>/", BlogDetailView.as_view(), name="blog_detail"),
    path("anuncie-aqui/", AdvertiseView.as_view(), name="advertise"),

    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/signup/", SignupView.as_view(), name="signup"),
    path("accounts/logout/", auth_views.LogoutView.as_view(next_page="aulas")),

    path("checkout/", CheckoutView.as_view(), name="checkout"),
    path("checkout/create/", create_order, name="checkout_create"),
    path("orders/<int:pk>/status/", order_status, name="order_status"),
    path("orders/<int:pk>/download/", download_pdf, name="order_download"),
    path("payments/webhook/mp/", mp_webhook, name="mp_webhook"),

    path("checkout/overlay/", CheckoutView.as_view(), name="checkout_overlay"),

     path("checkout/simulate_card_success/", checkout_views.simulate_card_success, name="simulate_card_success"),



    # favicon
    path("favicon.ico", RedirectView.as_view(url=settings.STATIC_URL + "favicon.ico", permanent=False)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
