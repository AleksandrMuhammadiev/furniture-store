from django import forms
from django_svg_image_form_field import SvgAndImageFormField
from .models import Category, ShippingAddress, Customer
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm, UserChangeForm


# Форма позваляющая преобразовать иконку в картинку для Django
class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        exclude = []
        field_classes = {
            'icon': SvgAndImageFormField
        }

class LoginForm(AuthenticationForm):
    username = forms.EmailField(label=False, widget=forms.EmailInput(attrs={
        'class': 'contact__section-input'
    }))
    password = forms.CharField(label=False, widget=forms.PasswordInput(attrs={
        'class': 'contact__section-input'
    }))


class RegisterForm(UserCreationForm):
    username = forms.EmailField(label=False, widget=forms.EmailInput(attrs={
        'class': 'contact__section-input'
    }))

    first_name = forms.CharField(label=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    last_name = forms.CharField(label=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    phone = forms.CharField(label=False, widget=forms.TelInput(attrs={
        'class': 'contact__section-input'
    }))

    password1 = forms.CharField(label=False, widget=forms.PasswordInput(attrs={
        'class': 'contact__section-input'
    }))

    password2 = forms.CharField(label=False, widget=forms.PasswordInput(attrs={
        'class': 'contact__section-input'
    }))

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'password1', 'password2')


class ShippingForm(forms.ModelForm):
    class Meta:
        model = ShippingAddress
        fields = ('phone', 'region', 'city', 'home', 'flat', 'street', 'comment')
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'contact__section-input'
            }),

            'home': forms.TextInput(attrs={
                'class': 'contact__section-input'
            }),

            'street': forms.TextInput(attrs={
                'class': 'contact__section-input'
            }),

            'flat': forms.TextInput(attrs={
                'class': 'contact__section-input'
            }),

            'region': forms.Select(attrs={
                'class': 'contact__section-input'
            }),

            'city': forms.Select(attrs={
                'class': 'contact__section-input'
            }),

            'comment': forms.Textarea(attrs={
                'class': 'contact__section-input'
            })

        }


class EditAccountForm(UserChangeForm):
    first_name = forms.CharField(label=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    last_name = forms.CharField(label=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    username = forms.EmailField(label=False, widget=forms.EmailInput(attrs={
        'class': 'contact__section-input'
    }))

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username')


class EditCustomerForm(forms.ModelForm):
    region = forms.CharField(label=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    city = forms.CharField(label=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    street = forms.CharField(label=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    home = forms.CharField(label=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    flat = forms.CharField(label=False, widget=forms.TextInput(attrs={
        'class': 'contact__section-input'
    }))

    phone = forms.CharField(label=False, widget=forms.TelInput(attrs={
        'class': 'contact__section-input'
    }))

    class Meta:
        model = Customer
        fields = ('region', 'city', 'street', 'home', 'flat', 'phone')















