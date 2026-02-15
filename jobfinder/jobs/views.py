from django.shortcuts import redirect, render, get_object_or_404
from .models import Job
from accounts.models import JobSeeker, Recruiter

def index(request):
    template_data = {
        "title": "Browse Jobs",
        "jobs": Job.objects.all(),
    }
    return render(request, "jobs/index.html", {"template_data": template_data})

def show(request, id):
    job = Job.objects.get(id=id)
    template_data = {
        "job": job,
        "recruiter": Recruiter.objects.get(user=job.recruiter.user),
        # only jobseekers will see apply button
        "is_jobseeker": request.user.groups.filter(name='JobSeeker').exists(),
    }
    if template_data["is_jobseeker"]:
        seeker = get_object_or_404(JobSeeker, user=request.user)
        template_data["is_profile_complete"] = seeker.is_profile_complete()
    return render(request, "jobs/show.html", {"template_data": template_data})

def apply(request, id):
    return redirect("applications.index")
