from django import forms
from django.contrib.auth.forms import (
    UserCreationForm,
    AuthenticationForm,
    PasswordChangeForm,
)
from django.contrib.auth.models import User

# Shared widget styling so every auth field matches the Library design.
INPUT = {'class': 'form-control'}


class SignUpForm(UserCreationForm):
    """
    Extends Django's built-in UserCreationForm.
    The parent already handles: username uniqueness, password1/password2
    matching, and running Django's password validators (length, common
    passwords, all-numeric, similarity to username).
    We add email + first/last name on top.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={**INPUT, 'placeholder': 'you@example.com'}),
        help_text='We use this for password resets.',
    )
    first_name = forms.CharField(
        max_length=30, required=False,
        widget=forms.TextInput(attrs={**INPUT, 'placeholder': 'First name'}),
    )
    last_name = forms.CharField(
        max_length=30, required=False,
        widget=forms.TextInput(attrs={**INPUT, 'placeholder': 'Last name'}),
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # UserCreationForm builds username/password1/password2 itself,
        # so we style them here rather than in Meta.widgets.
        self.fields['username'].widget.attrs.update({**INPUT, 'placeholder': 'Choose a username'})
        self.fields['password1'].widget.attrs.update({**INPUT, 'placeholder': 'Create a password'})
        self.fields['password2'].widget.attrs.update({**INPUT, 'placeholder': 'Repeat the password'})

    def clean_email(self):
        """Django's User.email is NOT unique by default — enforce it ourselves."""
        email = self.cleaned_data['email'].lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)   # hashes the password for us
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data.get('first_name', '')
        user.last_name = self.cleaned_data.get('last_name', '')
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    """Built-in AuthenticationForm, restyled. It handles credential checking."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({**INPUT, 'placeholder': 'Username', 'autofocus': True})
        self.fields['password'].widget.attrs.update({**INPUT, 'placeholder': 'Password'})


class StyledPasswordChangeForm(PasswordChangeForm):
    """Built-in password change, restyled. Requires the old password."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ('old_password', 'new_password1', 'new_password2'):
            self.fields[name].widget.attrs.update(INPUT)


class ProfileForm(forms.ModelForm):
    """Edit the fields on the built-in User that are safe to change."""
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs=INPUT),
            'last_name': forms.TextInput(attrs=INPUT),
            'email': forms.EmailInput(attrs=INPUT),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].lower().strip()
        # exclude self, or you'd collide with your own current email
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Another account already uses this email.')
        return email
