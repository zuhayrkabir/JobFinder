from django.http import Http404
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Application

@login_required
def applications(request):
    
    if hasattr(request.user, "seeker_profile"):
        template_data = {
            "applications": Application.objects.filter(applicant__user=request.user),
        }
        return render(request, 'applications/seeker_applications.html', {"template_data": template_data})
    
    elif hasattr(request.user, "recruiter_profile"):
        template_data = {
            "applications": Application.objects.filter(job__recruiter=request.user.recruiter_profile),
        }
        return render(request, 'applications/recruiter_applications.html', {"template_data": template_data})
    
    raise Http404(f"User {request.user} is not a JobSeeker or Recruiter.")

@login_required
def duplicate(request):
    return render(request, "applications/duplicate.html")
