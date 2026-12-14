from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Topic, Application, Category, Profile
from .forms import RegisterForm, TopicForm, ApplicationForm, ProfileUpdateForm

def get_or_create_profile(user):
    profile, _ = Profile.objects.get_or_create(
        user=user,
        defaults={'role': 'teacher', 'group_or_dept': 'Администрация'}
    )
    return profile

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('topic_list')
    else:
        form = RegisterForm()
    return render(request, 'projects/register.html', {'form': form})

@login_required
def topic_list(request):
    get_or_create_profile(request.user)
    topics = Topic.objects.filter(is_archived=False).select_related('category', 'teacher')
    categories = Category.objects.all()

    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    only_free = request.GET.get('free', '')

    if query:
        topics = topics.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category_id:
        topics = topics.filter(category_id=category_id)
    if only_free == '1':
        topics = [t for t in topics if not t.is_full()]

    return render(request, 'projects/topic_list.html', {
        'topics': topics,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
        'only_free': only_free,
    })

@login_required
def topic_detail(request, pk):
    topic = get_object_or_404(Topic, pk=pk)
    profile = get_or_create_profile(request.user)
    user_role = profile.role
    applications = topic.applications.select_related('student', 'student__profile') if user_role == 'teacher' else None
    existing_app = Application.objects.filter(student=request.user, topic=topic).exclude(status='cancelled').first()

    if request.method == 'POST' and user_role == 'student':
        if Application.objects.filter(student=request.user, status='approved').exists():
            messages.error(request, 'Ошибка: Вам уже утверждена тема проекта. Выбрать вторую тему нельзя.')
            return redirect('topic_detail', pk=pk)

        if topic.is_full():
            messages.error(request, 'Ошибка: Лимит студентов по данной теме уже исчерпан.')
            return redirect('topic_detail', pk=pk)

        if existing_app:
            messages.warning(request, 'Вы уже подали активную заявку на эту тему.')
            return redirect('topic_detail', pk=pk)

        form = ApplicationForm(request.POST)
        if form.is_valid():
            app = form.save(commit=False)
            app.student = request.user
            app.topic = topic
            app.save()
            messages.success(request, 'Заявка успешно отправлена преподавателю!')
            return redirect('my_applications')
    else:
        form = ApplicationForm()

    return render(request, 'projects/topic_detail.html', {
        'topic': topic,
        'form': form,
        'applications': applications,
        'existing_app': existing_app,
    })

@login_required
def topic_create(request):
    profile = get_or_create_profile(request.user)
    if profile.role != 'teacher':
        messages.error(request, 'Доступ запрещен: создавать темы могут только преподаватели.')
        return redirect('topic_list')

    if request.method == 'POST':
        form = TopicForm(request.POST)
        if form.is_valid():
            topic = form.save(commit=False)
            topic.teacher = request.user
            topic.save()
            messages.success(request, 'Тема успешно опубликована!')
            return redirect('topic_list')
    else:
        form = TopicForm()
    return render(request, 'projects/topic_form.html', {'form': form, 'title': 'Создать тему'})

@login_required
def topic_edit(request, pk):
    topic = get_object_or_404(Topic, pk=pk)
    if request.user != topic.teacher:
        messages.error(request, 'Вы можете редактировать только свои темы.')
        return redirect('topic_list')

    if request.method == 'POST':
        form = TopicForm(request.POST, instance=topic)
        if form.is_valid():
            updated_topic = form.save(commit=False)
            if updated_topic.max_students < topic.approved_count():
                messages.error(request, f'Нельзя установить лимит меньше уже утвержденных студентов ({topic.approved_count()}).')
            else:
                updated_topic.save()
                messages.success(request, 'Тема обновлена.')
                return redirect('topic_detail', pk=pk)
    else:
        form = TopicForm(instance=topic)
    return render(request, 'projects/topic_form.html', {'form': form, 'title': 'Редактировать тему'})

@login_required
def topic_archive(request, pk):
    topic = get_object_or_404(Topic, pk=pk)
    if request.user != topic.teacher:
        messages.error(request, 'Недостаточно прав.')
        return redirect('topic_list')
    topic.is_archived = True
    topic.save()
    messages.info(request, 'Тема перенесена в архив (история заявок сохранена).')
    return redirect('topic_list')

@login_required
def handle_application(request, app_id, action):
    app = get_object_or_404(Application, pk=app_id)
    if request.user != app.topic.teacher:
        messages.error(request, 'Управлять заявками может только автор темы.')
        return redirect('topic_list')

    if action == 'approve':
        if app.topic.is_full():
            messages.error(request, 'Невозможно утвердить: достигнут лимит студентов на эту тему!')
        elif Application.objects.filter(student=app.student, status='approved').exists():
            messages.error(request, f'Невозможно утвердить: за студентом {app.student.get_full_name()} уже закреплена другая тема!')
        else:
            app.status = 'approved'
            app.save()
            Application.objects.filter(student=app.student, status='pending').exclude(pk=app.pk).update(status='rejected')
            messages.success(request, f'Студент {app.student.get_full_name()} утвержден на тему!')
    elif action == 'reject':
        app.status = 'rejected'
        app.save()
        messages.info(request, 'Заявка отклонена.')

    return redirect('topic_detail', pk=app.topic.pk)

@login_required
def my_applications(request):
    profile = get_or_create_profile(request.user)
    if profile.role == 'student':
        apps = Application.objects.filter(student=request.user).select_related('topic', 'topic__teacher')
        return render(request, 'projects/my_applications.html', {'applications': apps})
    else:
        my_topics = Topic.objects.filter(teacher=request.user)
        return render(request, 'projects/my_applications.html', {'my_topics': my_topics})

@login_required
def cancel_application(request, app_id):
    app = get_object_or_404(Application, pk=app_id, student=request.user)
    if app.status == 'pending':
        app.status = 'cancelled'
        app.save()
        messages.info(request, 'Заявка отозвана.')
    else:
        messages.error(request, 'Нельзя отозвать уже рассмотренную заявку.')
    return redirect('my_applications')

@login_required
def edit_profile(request):
    profile = get_or_create_profile(request.user)
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные профиля успешно обновлены!')
            return redirect('my_applications')
    else:
        form = ProfileUpdateForm(instance=profile)
    return render(request, 'projects/edit_profile.html', {'form': form})

@login_required
def delete_account(request):
    if request.method == 'POST':
        user = request.user
        logout(request)
        user.delete()
        messages.info(request, 'Ваш аккаунт был полностью удалён.')
        return redirect('login')
    return redirect('my_applications')
