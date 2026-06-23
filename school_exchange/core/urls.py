# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('apropos/', views.AboutView.as_view(), name='about'),
]