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
        fields = ['title', 'category', 'image_url', 'description', 'max_students']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'image_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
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

class ProfileUpdateForm(forms.ModelForm):
    first_name = forms.CharField(max_length=50, required=True, label='Имя')
    last_name = forms.CharField(max_length=50, required=True, label='Фамилия')

    class Meta:
        model = Profile
        fields = ['group_or_dept', 'avatar']
        labels = {
            'group_or_dept': 'Группа или Кафедра',
            'avatar': 'Загрузить фото (JPG, PNG)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            profile.save()
        return profile
