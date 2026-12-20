from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('sale/', views.sale, name='sale'),
    path('sale/<str:vin>', views.sale_details, name='sale_details'),
    path('cars/', views.cars, name='cars'),
    path('cars/create', views.create_cars, name='create_cars'),
    path('clients/', views.clients, name='clients'),
    path('service/', views.service, name='service'),
    path('service/schedule/', views.schedule_appointment, name='schedule_appointment'),
    path('service/<int:appointment_id>/', views.appointment_details, name='appointment_details'),
    path('service/<int:appointment_id>/dropoff/', views.record_dropoff, name='record_dropoff'),
    path('service/<int:appointment_id>/parts/<int:performed_id>/', views.record_part_used, name='record_part_used'),
    path('service/<int:appointment_id>/pickup/', views.record_pickup, name='record_pickup'),
    path('service/<int:appointment_id>/bill/', views.service_bill, name='service_bill'),
    path('stats_dashboard/', views.stats_dashboard, name='stats_dashboard')
]