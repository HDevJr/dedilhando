from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class SignupForm(UserCreationForm):
    email = forms.EmailField(label="E-mail", required=True,
                             widget=forms.EmailInput(attrs={"placeholder": "seu@email.com"}))

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {
            "username": "Usuário",
            "password1": "Senha",
            "password2": "Confirme a senha",
        }
        help_texts = {f: "" for f in fields}
        widgets = {
            "username": forms.TextInput(attrs={"placeholder": "seu-usuario"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.help_text = ""
            f.widget.attrs.update({"class": "auth-input"})
        self.fields["password1"].widget.attrs.update({"autocomplete": "new-password"})
        self.fields["password2"].widget.attrs.update({"autocomplete": "new-password"})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
