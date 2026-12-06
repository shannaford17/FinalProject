from django.urls import path
from . import views

urlpatterns = [
    path('cars/', views.cars, name='cars'),
    path('cars/create', views.create_cars, name='create_cars'),
]