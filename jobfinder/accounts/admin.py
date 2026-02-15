from django.contrib import admin
from .models import Seeker, JobRecruiter, JobSeeker, Experience, Education, Project

#Model Registrations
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

class ExperienceInline(admin.TabularInline):
    model = Experience
    extra = 1 
    fields = ("company", "role", "start_date", "end_date", "description")

class EducationInline(admin.TabularInline):
    model = Education
    extra = 1
    fields = ("institution", "degree", "graduation_year")

class ProjectInline(admin.TabularInline):
    model = Project
    extra = 1
    fields = ("title", "description", "url")

# @admin.register(JobSeeker)
# class JobSeekerAdmin(admin.ModelAdmin):
#     list_display = ("id", "user")
#     search_fields = ("user__email", "user__username")
#     inlines = [ExperienceInline, EducationInline, ProjectInline]


        