from django.contrib import admin
from .models import Seeker, JobRecruiter

@admin.register(Seeker)
class JobSeekerAdmin(admin.ModelAdmin):
    list_display = ['email']
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(groups__name='JobSeeker')

@admin.register(JobRecruiter)
class RecruiterAdmin(admin.ModelAdmin):
    list_display = ['email']
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(groups__name='Recruiter')