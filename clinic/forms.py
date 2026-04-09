from django import forms
from django.contrib.auth.models import User
from .models import Doctor, Patient, Appointment, Profile


class DoctorCreateForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    specialization = forms.CharField(max_length=255, required=False)


class PatientCreateForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    age = forms.IntegerField(required=False)
    diagnosis = forms.CharField(max_length=100) 
    doctor = forms.ModelChoiceField(queryset=Doctor.objects.all())
    doctor = forms.ModelChoiceField(queryset=Doctor.objects.all(),empty_label='Select doctor')

    class Meta:
        model = Patient
        fields = ['doctor','age']


class AppointmentCreateForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor', 'patient', 'appointment_date',  'appointment_time','notes']
        widgets = {
            'appointment_date': forms.DateInput(attrs={'type': 'date'}),
            'appointment_time': forms.TimeInput(attrs={'type': 'time'}),
        }