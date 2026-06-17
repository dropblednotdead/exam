import re
from django import forms
from django.contrib.auth.models import User
from .models import PassengerProfile, BookingRequest

class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'input'})

class RegistrationForm(StyledFormMixin, forms.ModelForm):
    username = forms.CharField(label="Логин", min_length=6, max_length=150)
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput, min_length=8)
    password_confirm = forms.CharField(label="Подтверждение пароля", widget=forms.PasswordInput)
    fio = forms.CharField(label="ФИО", max_length=255)
    birth_date = forms.DateField(label="Дата рождения", widget=forms.DateInput(attrs={'type': 'date'}))
    phone = forms.CharField(label="Телефон", max_length=20)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def clean_username(self):
        username = self.cleaned_data['username']
        if not re.match(r'^[a-zA-Z0-9]+$', username):
            raise forms.ValidationError("Логин должен содержать только латинские буквы и цифры.")
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Этот логин уже занят.")
        return username

    def clean_fio(self):
        fio = self.cleaned_data.get('fio', '').strip()
        if not re.match(r'^[a-zA-Z]+\s+[a-zA-Z]+\s+[a-zA-Z]+$', fio):
            raise forms.ValidationError("ФИО должно состоять ровно из трех слов на латинице.")
        return fio

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', "Пароли не совпадают.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            PassengerProfile.objects.create(
                user=user,
                fio=self.cleaned_data['fio'],
                birth_date=self.cleaned_data['birth_date'],
                phone=self.cleaned_data['phone']
            )
        return user


class LoginForm(StyledFormMixin, forms.Form):
    username = forms.CharField(label="Логин", max_length=150)
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)


class BookingForm(StyledFormMixin, forms.ModelForm):
    start_date = forms.DateField(
        label="Дата начала обучения", 
        widget=forms.DateInput(attrs={'type': 'date'}),
        input_formats=['%Y-%m-%d', '%d.%m.%Y']
    )

    class Meta:
        model = BookingRequest
        fields = ['transport', 'start_date', 'payment_method']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['transport'].empty_label = 'Выберите транспорт...'
        
        choices = self.fields['payment_method'].choices
        self.fields['payment_method'].choices = [('', 'Выберите способ оплаты...')] + [c for c in choices if c[0] != '']

        self.fields['transport'].widget.attrs.update({'class': 'input select'})
        self.fields['payment_method'].widget.attrs.update({'class': 'input select'})


from .models import BookingReview
class ReviewForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = BookingReview
        fields = ['mark', 'text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3}),
            'mark': forms.Select()
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        choices = self.fields['mark'].choices
        self.fields['mark'].choices = [('', 'Выберите оценку...')] + [c for c in choices if c[0] != '']

class AdminFilterForm(StyledFormMixin, forms.Form):
    status = forms.ChoiceField(
        choices=[('', 'Все статусы'), ('new', 'Новая'), ('in_process', 'Идет обучение'), ('finished', 'Завершено')],
        required=False, label="Статус"
    )
    sort_by = forms.ChoiceField(
        choices=[
            ('-created_at', 'Сначала новые'),
            ('created_at', 'Сначала старые'),
            ('start_date', 'По дате старта (ближайшие)'),
            ('passenger__fio', 'По ФИО (А-Я)')
        ],
        required=False, label="Сортировка"
    )

class AdminStatusForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = BookingRequest
        fields = ['status']
