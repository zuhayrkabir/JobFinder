from django.http import Http404
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Application

@login_required
def applications(request):
    if request.user.groups.filter(name='JobSeeker').exists():
        template_data = {
            "applications": Application.objects.filter(applicant__user=request.user),
        }
        print(request.user.email)
        print(template_data["applications"])
        return render(request, 'applications/seeker_applications.html', {"template_data": template_data})
    elif request.user.groups.filter(name='Recruiter').exists():
        return render(request, 'applications/recruiter_applications.html')
    raise Http404(f"User {request.user} is not a JobSeeker or Recruiter.")
