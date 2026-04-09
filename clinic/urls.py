from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('doctor/add/', views.create_doctor, name='add_doctor'),
    path('patient/add/', views.create_patient, name='create_patient'),
    path('appointment/add/', views.create_appointment, name='create_appointment'),
    path('logout/', views.custom_logout, name='logout'),
    path('appointment/edit/<int:appointment_id>/', views.edit_appointment, name='edit_appointment'),
    path('appointment/delete/<int:appointment_id>/', views.delete_appointment, name='delete_appointment'),
    path('doctor/edit/<int:doctor_id>/', views.edit_doctor, name='edit_doctor'),
    path('doctor/delete/<int:doctor_id>/', views.delete_doctor, name='delete_doctor'),   
    path('patient/edit/<int:patient_id>/', views.edit_patient, name='edit_patient'),
    path('patient/delete/<int:patient_id>/', views.delete_patient, name='delete_patient'),
    path('appointment/create/',views.create_appoinment_patient,name='create_appointment_patient'),
    path('login/',auth_views.LoginView.as_view(template_name='clinic/login.html'),name='login'),
    path('api/patients/', views.api_patients),
    path('api/doctors/', views.api_doctors),
    path('api/appointments/', views.api_appointments),
    path('chat/<int:patient_id>/', views.chat_view, name='chat'),
    path('doctor/dashboard/',views.doctor_dashboard,name='doctor_dashboard'),
    path('patient/dashboard/',views.patient_dashboard,name='patient_dashboard')
]