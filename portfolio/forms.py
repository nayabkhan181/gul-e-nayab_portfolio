from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm

from .models import ContactMessage

TAILWIND_INPUT_CLASSES = (
    'w-full rounded-xl border border-slate-300 dark:border-white/10 '
    'bg-slate-50 dark:bg-elevated px-4 py-3 text-sm text-slate-900 '
    'dark:text-slate-100 placeholder-slate-400 dark:placeholder-slate-500 '
    'focus:outline-none focus:border-emerald-500 dark:focus:border-emerald-400 '
    'focus:ring-2 focus:ring-emerald-500/20 transition'
)


class ContactForm(forms.ModelForm):
    """Validated contact form connected to SQLite via ContactMessage."""

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class': TAILWIND_INPUT_CLASSES,
                    'placeholder': 'Your full name',
                    'autocomplete': 'name',
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'class': TAILWIND_INPUT_CLASSES,
                    'placeholder': 'you@example.com',
                    'autocomplete': 'email',
                }
            ),
            'subject': forms.TextInput(
                attrs={
                    'class': TAILWIND_INPUT_CLASSES,
                    'placeholder': 'Project inquiry, collaboration, or role',
                }
            ),
            'message': forms.Textarea(
                attrs={
                    'class': TAILWIND_INPUT_CLASSES,
                    'rows': 5,
                    'placeholder': 'Tell me about your project goals, timeline, or question...',
                }
            ),
        }

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if len(name) < 2:
            raise forms.ValidationError('Please enter at least 2 characters for your name.')
        return name

    def clean_message(self):
        message = self.cleaned_data['message'].strip()
        if len(message) < 10:
            raise forms.ValidationError('Please write a message of at least 10 characters.')
        return message


class OwnerAuthenticationForm(AuthenticationForm):
    """Allow owner login via username or email and require superuser privileges."""

    def clean(self):
        username_input = (self.cleaned_data.get('username') or '').strip()
        if username_input:
            self.cleaned_data['username'] = username_input
            if '@' in username_input:
                UserModel = get_user_model()
                matched = UserModel.objects.filter(email__iexact=username_input).first()
                if matched:
                    self.cleaned_data['username'] = matched.get_username()

        cleaned = super().clean()
        user = self.get_user()
        if user is not None and not (user.is_active and user.is_staff and user.is_superuser):
            raise forms.ValidationError(
                'This login is restricted to the site owner administrator.'
            )
        return cleaned
