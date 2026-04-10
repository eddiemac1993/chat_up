from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Discovery & Main Feed
    path('', views.home_view, name='home'),
    
    # User Authentication
    path('signup/', views.signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='chat_up/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Profile Management
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),
    
    # Chatting System
    # We use <str:username> to identify the person you want to 'pick up' a chat with
    path('chat/<str:username>/', views.chat_view, name='chat'),
]