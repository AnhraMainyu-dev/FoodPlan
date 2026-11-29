from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.utils import timezone

from .models import (
    Allergy,
    DietType,
    MealType,
    PersonOption,
    PromoCode,
    SubscriptionDuration,
    User,
)


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean_username(self):
        username = self.cleaned_data["username"]
        if "@" in username and not User.objects.filter(username=username).exists():
            try:
                return User.objects.get(email__iexact=username).username
            except User.DoesNotExist:
                pass
        return username


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(max_length=254)

    class Meta:
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Эта почта уже занята")
        return email


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "email", "avatar"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "avatar": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }


class OrderForm(forms.Form):
    diet_type = forms.ModelChoiceField(DietType.objects.all())
    duration = forms.ModelChoiceField(SubscriptionDuration.objects.all())
    meal_types = forms.ModelMultipleChoiceField(MealType.objects.all())
    persons = forms.ModelChoiceField(PersonOption.objects.all())
    allergies = forms.ModelMultipleChoiceField(Allergy.objects.all(), required=False)
    promocode = forms.CharField(max_length=30, required=False)

    def clean_promocode(self):
        code = self.cleaned_data["promocode"].strip()
        if not code:
            return None

        try:
            return PromoCode.objects.get(
                code__iexact=code,
                is_active=True,
                valid_until__gte=timezone.localdate(),
            )
        except PromoCode.DoesNotExist:
            raise forms.ValidationError("Промокод недействителен")
