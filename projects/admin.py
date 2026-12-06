from django.contrib import admin
from .models import Profile, Category, Topic, Application


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'group_or_dept')
    list_filter = ('role',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'teacher', 'max_students', 'approved_count', 'is_archived')
    list_filter = ('category', 'is_archived')
    search_fields = ('title', 'description')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'topic', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('student__username', 'topic__title')
