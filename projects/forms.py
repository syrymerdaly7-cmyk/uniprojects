from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Topic, Application, Profile


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True, label='Имя')
    last_name = forms.CharField(max_length=50, required=True, label='Фамилия')
    role = forms.ChoiceField(choices=Profile.ROLE_CHOICES, label='Кто вы?')
    group_or_dept = forms.CharField(max_length=100, required=True, label='Группа (для студента) или Кафедра (для преподавателя)')

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            Profile.objects.create(
                user=user,
                role=self.cleaned_data['role'],
                group_or_dept=self.cleaned_data['group_or_dept']
            )
        return user


class TopicForm(forms.ModelForm):
    class Meta:
        model = Topic
        fields = ['title', 'category', 'description', 'max_students']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'max_students': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['motivation']
        widgets = {
            'motivation': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Опишите ваш стек технологий и почему хотите взять эту тему...'
            }),
        }
