from django.urls import path
from . import views

urlpatterns = [
    path('', views.ExchangeListView.as_view(), name='exchange_list'),
    path('demander/<int:material_pk>/', views.ExchangeCreateView.as_view(), name='exchange_request'),
    path('<int:pk>/', views.ExchangeDetailView.as_view(), name='exchange_detail'),
    path('<int:pk>/statut/', views.ExchangeUpdateStatusView.as_view(), name='exchange_update_status'),
    path('<int:pk>/accepte/', views.ExchangeAcceptedView.as_view(), name='exchange_accepted'),
]