from django.urls import reverse_lazy
from django.views.generic import FormView
from django.contrib import messages
from .forms import SignupForm

class SignupView(FormView):
    template_name = "registration/signup.html"
    form_class = SignupForm
    success_url = reverse_lazy("login")
    def form_valid(self, form):
        form.save()
        messages.success(self.request, "Conta criada com sucesso! Faça login.")
        return super().form_valid(form)
