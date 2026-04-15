from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import logout
from datetime import datetime
from .models import Profile, Doctor, Patient, Appointment
from .forms import DoctorCreateForm, PatientCreateForm, AppointmentCreateForm


@login_required
def dashboard(request):

    print("USER",request.user)
    print("AUTH",request.user.is_authenticated)
    user = request.user

    try:
        profile = Profile.objects.get(user=user)
    except Profile.DoesNotExist:
        return render(request, 'clinic/no_profile.html')

    # 🔥 ADMIN
    if profile.role == 'admin':

       search = request.GET.get('search')
       doctor_id = request.GET.get('doctor')

       patients = Patient.objects.all()
       doctors = Doctor.objects.all()
       appointments = Appointment.objects.all().order_by('appointment_date', 'appointment_time')

    # 🔍 поиск
       if search:
        patients = patients.filter(
            userfirst__nameicontains=search
        ) | patients.filter(
            userlast__nameicontains=search
        )

    # 👨‍⚕️ фильтр
        
        if doctor_id:
            patients = patients.filter(doctor_id=doctor_id)
            appointments = appointments.filter(doctor_id=doctor_id)
        else:
            patients = Patient.objects.all()
            appointments = Appointment.objects.all()    

       return render(request, 'clinic/admin_dashboard.html', {
        'doctors': doctors,
        'patients': patients,
        'appointments': appointments,
        'search': search,
        'selected_doctor': doctor_id,
    })

    # 🔥 DOCTOR
    elif profile.role == 'doctor':
      doctor = Doctor.objects.filter(user=user).first()
      if not doctor:
          return render(request,'clinic/no_profile.html')
      patients = doctor.patients.all()
      appointments = doctor.appointments.all().order_by('appointment_date', 'appointment_time')    
      return render(request, 'clinic/doctor_dashboard.html', {
          'doctor': doctor,
          'patients': patients,
          'appointments': appointments,
      })

    # 🔥 PATIENT
    elif profile.role == 'patient':
        patient = Patient.objects.filter(user=user).first()

        if not patient:
            return render(request,'clinic/no_profile.html')

        appointments = patient.appointments.all().order_by('appointment_date', 'appointment_time')

        return render(request, 'clinic/patient_dashboard.html', {
            'patient': patient,
            'appointments': appointments,
        })

    return render(request, 'clinic/no_profile.html')


@login_required
def create_doctor(request):
    profile = Profile.objects.get(user=request.user)
    if profile.role != 'admin':
        return redirect('dashboard') 

    if request.method == 'POST':
        form = DoctorCreateForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
            )
            profile,created = Profile.objects.get_or_create(user=user)
            profile.role = 'doctor'
            profile.save()

            Doctor.objects.create(
                user=user,
                specialization=form.cleaned_data['specialization']
            )

            return redirect('dashboard')
    else:
        form = DoctorCreateForm()

    return render(request, 'clinic/form.html', {
        'form': form,
        'title': 'Add doctor'
    })


@login_required
def create_patient(request):
    profile = Profile.objects.get(user=request.user)

    if profile.role not in ['admin', 'doctor']:
        return redirect('dashboard')

    if request.method == 'POST':
        form = PatientCreateForm(request.POST)


        if profile.role == 'doctor':
            doctor = Doctor.objects.get(user=request.user)
        else:
            doctor = form.cleaned_data['doctor']

        if form.is_valid():

            username = form.cleaned_data['username']

            # 🔥 ПРОВЕРКА
            if User.objects.filter(username=username).exists():
                form.add_error('username', 'Username already exist')
            else:
                user = User.objects.create_user(
                    username=username,
                    password=form.cleaned_data['password'],
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                )
                
                profile,created = Profile.objects.get_or_create(user=user)
                profile.role = 'patient'
                profile.save()


                if profile.role == 'doctor':
                    doctor = Doctor.objects.get(user=request.user)
                else:
                    doctor = form.cleaned_data['doctor']

                Patient.objects.create(
                    user=user,
                    doctor=doctor,
                    age=form.cleaned_data['age'],
                    diagnosis=form.cleaned_data['diagnosis']
                )
                return redirect('dashboard')

    else:
        form = PatientCreateForm()

        if profile.role == 'doctor':
            form.fields.pop('doctor')

    return render(request, 'clinic/form.html', {
        'form': form,
        'title': 'Add patients'
    })

@login_required
def create_appointment(request):
    profile = Profile.objects.get(user=request.user)

    if profile.role not in ['admin', 'doctor']:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AppointmentCreateForm(request.POST)

        if profile.role == 'doctor':
            doctor = Doctor.objects.get(user=request.user)
            form.fields['doctor'].queryset = Doctor.objects.filter(id=doctor.id)
            form.fields['patient'].queryset = doctor.patients.all()

        if form.is_valid():
            appointment = form.save(commit=False)

            if appointment.patient.doctor != appointment.doctor:
                form.add_error('patient', 'Patient does not belongs to the Doctor')
            else:
                appointment.save()   
                return redirect('dashboard')

    else:
        form = AppointmentCreateForm()

    return render(request, 'clinic/form.html', {
        'form': form,
        'title': 'Create appointment'
    })

@login_required
def edit_doctor(request, doctor_id):
    profile = Profile.objects.get(user=request.user)

    if profile.role != 'admin':
        return redirect('dashboard')

    doctor = Doctor.objects.get(id=doctor_id)

    if request.method == 'POST':
        doctor.user.first_name = request.POST.get('first_name')
        doctor.user.last_name = request.POST.get('last_name')
        doctor.specialization = request.POST.get('specialization')
        doctor.save()
        return redirect('dashboard')

    return render(request, 'clinic/edit_doctor.html', {
        'doctor': doctor
    })


@login_required
def delete_doctor(request, doctor_id):
    profile = Profile.objects.get(user=request.user)

    if profile.role != 'admin':
        return redirect('dashboard')

    if request.method == 'POST':
        doctor = Doctor.objects.get(id=doctor_id)
        doctor.user.delete()

    return redirect('dashboard')


from .models import Patient, Doctor, Profile
@login_required
def edit_patient(request, patient_id):
    profile = Profile.objects.get(user=request.user)

    patient = Patient.objects.get(id=patient_id)
    doctors = Doctor.objects.all()
 
    if profile.role not in ['admin', 'doctor']:
        return redirect('dashboard')

    # доктор может только своих
    if profile.role == 'doctor':
        if patient.doctor.user != request.user:
            return redirect('dashboard')

    if request.method == 'POST':
        patient.user.first_name = request.POST.get('name')
        patient.user.last_name = request.POST.get('surname')
        patient.doctor_id = request.POST.get('doctor')
        patient.diagnosis  = request.POST.get('diagnosis')
        patient.age = request.POST.get('age')
        patient.user.save()
        patient.save()
        return redirect('dashboard')

    return render(request, 'clinic/edit_patient.html', {
        'patient': patient,
        'doctors':doctors,
    })

@login_required
def edit_appointment(request, appointment_id):
    profile = Profile.objects.get(user=request.user)

    appointment = Appointment.objects.get(id=appointment_id)

    if profile.role == 'doctor':
        if appointment.doctor.user != request.user:
            return redirect('dashboard')

    if request.method == 'POST':
        appointment.appointment_date = request.POST.get('appointment_date')
        appointment.appointment_time = request.POST.get('appointment_time')
        appointment.save()
        return redirect('dashboard')

    return render(request, 'clinic/edit_appointment.html', {
        'appointment': appointment
    })


@login_required
def delete_appointment(request, appointment_id):
    profile = Profile.objects.get(user=request.user)

    appointment = Appointment.objects.get(id=appointment_id)

    if profile.role == 'doctor':
        if appointment.doctor.user != request.user:
            return redirect('dashboard')

    if request.method == 'POST':
        appointment.delete()

    return redirect('dashboard')
from django.shortcuts import get_object_or_404, redirect
from .models import Patient

def delete_patient(request, patient_id):
    patient = get_object_or_404(Patient, id=patient_id)

    if request.method == "POST":
        patient.delete()

    return redirect('dashboard')

@login_required
def create_appoinment_patient(request):
    profile = Profile.objects.get(user=request.user)
   
    if profile.role != 'patient':
        return redirect('dashboard')

    patient = Patient.objects.get(user=request.user)
    doctors = Doctor.objects.all()

    if request.method == 'POST':
        doctor_id = request.POST.get('doctor')
        date = request.POST.get('date')
        time = request.POST.get('time')

        doctor = Doctor.objects.get(id=doctor_id)

        Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            appointment_date=date,
            appointment_time=time,
        )
        return redirect('dashboard')

    return render(request,'clinic/create_appointment_patient.html',{
        'doctors':doctors
    })

from .models import Message,Conversation
from django.contrib.auth.decorators import login_required

@login_required
def chat_view(request, patient_id):
    patient = Patient.objects.get(id=patient_id)
    profile = Profile.objects.get(user=request.user)

    if profile.role == 'doctor':
        doctor = Doctor.objects.get(user=request.user)
    else:
        doctor = patient.doctor     

    conversation, _ = Conversation.objects.get_or_create(
        doctor=doctor,
        patient=patient
    )

           
    if request.GET.get('delete'):
        msg = get_object_or_404(Message,id=request.GET.get('delete'))
        if msg.sender == request.user:
            msg.delete()
        return redirect('chat',patient_id=patient.id)
    
    if request.method == 'POST' and request.POST.get('edit_id'):
        msg = get_object_or_404(Message,id=request.POST.get('edit_id'))
        if msg.sender == request.user:
            msg.text = request.POST.get('text')
            msg.save()
        return redirect('chat',patient_id=patient.id)
    

    if request.method == 'POST' and not request.POST.get('edit_id'):
        text = request.POST.get('text')

        Message.objects.create(
            conversation=conversation,    
            sender=request.user,    
            receiver=patient.user,
            text=text
        )

        return redirect('chat', patient_id=patient.id)
    
    messages = Message.objects.filter(conversation=conversation).order_by('created_at')

    return render(request, 'clinic/chat.html', {
        'messages': messages,
        'patient': patient
    })

@login_required
def patient_dashboard(request):
    patient = Patient.objects.get(user=request.user)
    appointments = Appointment.objects.filter(patient=patient)

    return render(request,'clinic/patient_dashboard.html',{
        'patient':patient,
        'appointments':appointments,
    })

@login_required
def doctor_dashboard(request):
    doctor = Doctor.objects.get(user=request.user)
    patients = Patient.objects.filter(doctor=doctor)

    return render(request,'clinic/doctor_dashboard.html',{
        'patients':patients
    })

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Patient, Doctor, Appointment
from .serializers import PatientSerializer, DoctorSerializer, AppointmentSerializer

# 📌 Patients API
@api_view(['GET'])
def api_patients(request):
    patients = Patient.objects.all()
    serializer = PatientSerializer(patients, many=True)
    return Response(serializer.data)


# 📌 Doctors API
@api_view(['GET'])
def api_doctors(request):
    doctors = Doctor.objects.all()
    serializer = DoctorSerializer(doctors, many=True)
    return Response(serializer.data)


# 📌 Appointments API
@api_view(['GET'])
def api_appointments(request):
    appointments = Appointment.objects.all()
    serializer = AppointmentSerializer(appointments, many=True)
    return Response(serializer.data)

@login_required
def custom_logout(request):
    logout(request)
    return redirect('login')