# school_exchange/api_urls.py
from django.urls import path
from accounts.api import api_register, api_login
from materials.api import api_material_list, api_add_material
from exchanges.api import api_exchange_list, api_request_exchange, api_update_exchange

urlpatterns = [
    path('register/', api_register, name='api_register'),
    path('login/', api_login, name='api_login'),
    path('materials/', api_material_list, name='api_material_list'),
    path('materials/add/', api_add_material, name='api_add_material'),
    path('exchanges/', api_exchange_list, name='api_exchange_list'),
    path('exchanges/request/', api_request_exchange, name='api_request_exchange'),
    path('exchanges/<int:pk>/update/', api_update_exchange, name='api_update_exchange'),
]