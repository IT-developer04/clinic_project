from rest_framework import serializers
from .models import Patient,Doctor,Appointment

class PatientSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')

    class Meta:
        model = Patient
        fields = ['id','first_name','last_name','age','diagnosis','doctor']

class DoctorSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name')  
    last_name = serializers.CharField(source='user.last_name')
      
    class Meta:
        model = Doctor
        fields = ['id','first_name','last_name','specialization']

class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source='patient.user.first_name')
    doctor_name = serializers.CharField(source='doctor.user.first_name')

    class Meta:
        model = Appointment
        fields = ['id','appointment_date','appointment_time','patient_name','doctor_name']        