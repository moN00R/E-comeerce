from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from users.models import User


class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'autofocus': True}),
        label='email of phone number'
    )


class CustomUserCreationForm(UserCreationForm):
    password1 = forms.CharField(required=False)
    password2 = forms.CharField(required=False)

    class Meta:
        model = User
        fields = (
            'email',
            'phone_number',
            'is_provider',
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password1")
        is_provider = self.cleaned_data.get("is_provider")
        id_image = self.cleaned_data.get("id_image")
        paperwork_image = self.cleaned_data.get("paperwork_image")

        if is_provider and not (password and id_image and paperwork_image):
            raise forms.ValidationError("A password and images are required for provider users.")

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        if commit:
            user.save()

        return user
