from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator

class Profile(models.Model):
    ROLE_CHOICES = (
        ('student', 'Студент'),
        ('teacher', 'Преподаватель'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student', verbose_name='Роль')
    group_or_dept = models.CharField(max_length=100, verbose_name='Группа / Кафедра')
    avatar = models.FileField(upload_to='avatars/', blank=True, null=True, verbose_name='Фото профиля')

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.get_role_display()})"

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Направление')

    class Meta:
        verbose_name = 'Направление'
        verbose_name_plural = 'Направления'

    def __str__(self):
        return self.name

class Topic(models.Model):
    title = models.CharField(max_length=255, verbose_name='Название темы')
    description = models.TextField(verbose_name='Подробное описание, стек технологий и этапы')
    image_url = models.URLField(
        blank=True,
        null=True,
        verbose_name='Ссылка на обложку (необязательно)',
        default='https://unsplash.com'
    )
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='topics', verbose_name='Направление')
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_topics', verbose_name='Преподаватель')
    max_students = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name='Лимит студентов'
    )
    is_archived = models.BooleanField(default=False, verbose_name='В архиве')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Тема проекта'
        verbose_name_plural = 'Темы проектов'

    def approved_count(self):
        return self.applications.filter(status='approved').count()

    def free_slots(self):
        return max(0, self.max_students - self.approved_count())

    def is_full(self):
        return self.approved_count() >= self.max_students

    def __str__(self):
        return self.title

class Application(models.Model):
    STATUS_CHOICES = (
        ('pending', 'На рассмотрении'),
        ('approved', 'Утверждена'),
        ('rejected', 'Отклонена'),
        ('cancelled', 'Отозвана студентом'),
    )
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications', verbose_name='Студент')
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='applications', verbose_name='Тема')
    motivation = models.TextField(verbose_name='Сопроводительное письмо / навыки')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending', verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'

    def __str__(self):
        return f"{self.student.username} -> {self.topic.title} [{self.get_status_display()}]"
