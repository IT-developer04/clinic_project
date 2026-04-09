from django.contrib import admin
from .models import Profile,Doctor,Patient,Appointment

admin.site.register(Profile)
admin.site.site_header = 'Clinic Admin'
admin.site.site_title = 'Clinic Panel'
admin.site.index_title = 'Welcome to Admin Panel'

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('id','user')
    search_fields = ('name',)
@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('id','user','doctor','age',)
    list_filter = ('doctor',)
    search_fields = ('user__first_name','user__last_name',)
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('id','patient','doctor','appointment_date','appointment_time',)

    list_filter = ('doctor','appointment_date',)

    search_fields = ('patient__user__first_name','doctor__user__first_name',)

    date_hierarchy = 'appointment_date'