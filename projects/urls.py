from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='projects/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('', views.topic_list, name='topic_list'),
    path('topic/<int:pk>/', views.topic_detail, name='topic_detail'),
    path('topic/create/', views.topic_create, name='topic_create'),
    path('topic/<int:pk>/edit/', views.topic_edit, name='topic_edit'),
    path('topic/<int:pk>/archive/', views.topic_archive, name='topic_archive'),

    path('application/<int:app_id>/<str:action>/', views.handle_application, name='handle_application'),
    path('application/<int:app_id>/cancel/', views.cancel_application, name='cancel_application'),
    path('my-cabinet/', views.my_applications, name='my_applications'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/delete/', views.delete_account, name='delete_account'),
]
