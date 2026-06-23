# materials/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.MaterialListView.as_view(), name='material_list'),
    path('<int:pk>/', views.MaterialDetailView.as_view(), name='material_detail'),
    path('ajouter/', views.MaterialCreateView.as_view(), name='material_add'),
    path('<int:pk>/modifier/', views.MaterialUpdateView.as_view(), name='material_update'),
    path('<int:pk>/supprimer/', views.MaterialDeleteView.as_view(), name='material_delete'),
    path('mes-materiels/', views.MyMaterialsView.as_view(), name='my_materials'),
    path('<int:pk>/reactiver/', views.MaterialReactivateView.as_view(), name='material_reactivate'),
]