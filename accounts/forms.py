from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm, UsernameField
from django.utils import timezone

from accounts.groups import MEMBER
from accounts.models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        label='Email',
        help_text='Used only for studio notices.',
        error_messages={'required': 'Enter an email address.'},
    )
    field_order = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
    error_messages = {
        'password_mismatch': 'The two passwords do not match.',
    }

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['placeholder'] = 'Choose a username'
        self.fields['first_name'].required = True
        self.fields['first_name'].widget.attrs['placeholder'] = 'First name'
        self.fields['first_name'].error_messages['required'] = 'Enter your first name.'
        self.fields['last_name'].required = True
        self.fields['last_name'].widget.attrs['placeholder'] = 'Last name'
        self.fields['last_name'].error_messages['required'] = 'Enter your last name.'
        self.fields['email'].widget.attrs['placeholder'] = 'you@example.com'
        self.fields['password1'].widget.attrs['placeholder'] = 'Create a password'
        self.fields['password1'].help_text = 'At least 8 characters. Not only numbers.'
        self.fields['password2'].widget.attrs['placeholder'] = 'Repeat your password'
        self.fields['password2'].help_text = 'Enter the same password as above, for verification.'

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        from django.contrib.auth.models import Group

        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.membership_started = timezone.localdate()
        if commit:
            user.save()
            user.groups.add(Group.objects.get(name=MEMBER))
        return user


class StudioLoginForm(AuthenticationForm):
    username = UsernameField(
        label='Username',
        widget=forms.TextInput(attrs={'placeholder': 'Username', 'autofocus': True}),
    )
    error_messages = {
        'invalid_login': 'That username and password do not match.',
        'inactive': 'This account is disabled.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password'].widget.attrs['placeholder'] = 'Password'


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'bio',
            'membership_started',
        )
        labels = {
            'membership_started': 'Member since',
        }
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'What do you make?'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].disabled = True
        self.fields['username'].help_text = 'The username stays as it was when you joined.'
        self.fields['membership_started'].disabled = True
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['email'].required = True
        self.fields['phone'].widget.attrs['placeholder'] = '+359...'
        self.fields['email'].widget.attrs['placeholder'] = 'you@example.com'

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        taken = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if taken.exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email