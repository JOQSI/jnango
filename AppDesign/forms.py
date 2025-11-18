from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import user_registrated, AdvUser, InteriorDesignRequest, Category


class RegisterUserForm(forms.ModelForm):
    full_name = forms.CharField(
        required=True,
        label='Ф.И.О.',
        widget=forms.TextInput()
    )
    email = forms.CharField(
        required=True,
        label='Адрес электронной почты',
        widget=forms.TextInput()
    )
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput,
        help_text=''
    )
    password2 = forms.CharField(
        label='Пароль (повторно)',
        widget=forms.PasswordInput,
        help_text='Повторите тот же самый пароль еще раз'
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        return email

    def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        return password1

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Введенные пароли не совпадают')

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        user.is_active = True
        user.is_activated = True
        if commit:
            user.save()
            user_registrated.send(RegisterUserForm, instance=user)
        return user

    class Meta:
        model = AdvUser
        fields = ('full_name', 'username', 'email', 'password1', 'password2', 'send_messages')


class InteriorDesignRequestForm(forms.ModelForm):
    new_category = forms.CharField(max_length=100, required=False, label="Категория")
    is_urgent = forms.BooleanField(required=False, label='Срочность')

    class Meta:
        model = InteriorDesignRequest
        fields = ['name', 'email', 'phone', 'project_description', 'design_image', 'new_category', 'is_urgent']
        widgets = {
            'project_description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_new_category(self):
        category_name = self.cleaned_data.get('new_category')
        if category_name:
            category, created = Category.objects.get_or_create(name=category_name)
            return category
        return None