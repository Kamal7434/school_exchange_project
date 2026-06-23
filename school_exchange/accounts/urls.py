# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('inscription/', views.RegisterView.as_view(), name='register'),
    path('connexion/', views.LoginView.as_view(), name='login'),
    path('deconnexion/', views.logout_view, name='logout'),
    path('profil/', views.ProfileUpdateView.as_view(), name='profile'),
]