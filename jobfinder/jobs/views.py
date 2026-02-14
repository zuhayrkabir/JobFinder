from django.shortcuts import render
from .models import Job

def index(request):
    template_data = {
        "title": "Browse Jobs",
        "jobs": Job.objects.all(),
    }
    return render(request, "jobs/index.html", {"template_data": template_data})
