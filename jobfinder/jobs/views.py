import json
import math
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from requests import request
from .models import Job
from .forms import JobForm
from accounts.models import JobSeeker, Recruiter
from applications.models import Application
from django.contrib.auth.decorators import login_required
import re


def _tokenize_keywords(text: str) -> set[str]:
    if not text:
        return set()
    tokens = [t.strip(".") for t in re.findall(r"[A-Za-z0-9\+#\.]+", text.lower())]
    stop = {
        "and", "or", "the", "a", "an", "to", "of", "in", "for", "with", "on", "at", "by",
        "is", "are", "be", "as", "from", "this", "that",
    }
    keep_single = {"c", "r"}  # important 1-letter language skills
    return {t for t in tokens if (len(t) > 1 or t in keep_single) and t not in stop}

def haversine_miles(lat1, lon1, lat2, lon2):
    # Radius of Earth in miles
    R = 3958.8

    lat1 = math.radians(float(lat1))
    lon1 = math.radians(float(lon1))
    lat2 = math.radians(float(lat2))
    lon2 = math.radians(float(lon2))

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))

    return R * c

def index(request):
    
    # extract query/filters
    searchQuery = (request.GET.get("searchQuery", "")).strip()
    filter_title = request.GET.get("filter_title") == "on"
    filter_description = request.GET.get("filter_description") == "on"
    filter_skills = request.GET.get("filter_skills") == "on"
    filter_location = request.GET.get("filter_location") == "on"
    min_salary = request.GET.get("min_salary")
    max_salary = request.GET.get("max_salary")
    max_distance = request.GET.get("max_distance")
    filter_onsite = request.GET.get("filter_onsite") == "on"
    filter_remote = request.GET.get("filter_remote") == "on"
    filter_visa = request.GET.get("filter_visa") == "on"
    filter_recommendations = request.GET.get("filter_recommendations") == "on"

    jobs_qs = Job.objects.select_related("recruiter")

    filter = Q() # empty filter
    # search filters:
    if searchQuery:
        if filter_title:
            filter |= Q(title__icontains=searchQuery)
        if filter_description:
            filter |= Q(description__icontains=searchQuery)
        if filter_skills:
            filter |= Q(skills__icontains=searchQuery)
        if filter_location:
            filter |= Q(location__icontains=searchQuery)
    # salary filters:
    if min_salary:
        filter &= Q(salary__gte=min_salary)
    if max_salary:
        filter &= Q(salary__lte=max_salary)
    
    # boolean filters:
    if filter_onsite and not filter_remote:
        filter &= Q(remote=False)
    elif filter_remote and not filter_onsite:
        filter &= Q(remote=True)
    if filter_visa:
        filter &= Q(visa_sponsorship=True)

    jobs_qs = jobs_qs.filter(filter)

    jobs = list(jobs_qs.order_by("-id")) # can also do "title"
    if max_distance:
        try:
            max_distance_value = float(max_distance)

            if (
                request.user.is_authenticated
                and hasattr(request.user, "seeker_profile")
                and request.user.seeker_profile.latitude is not None
                and request.user.seeker_profile.longitude is not None
            ):
                user_lat = request.user.seeker_profile.latitude
                user_lng = request.user.seeker_profile.longitude

                filtered_jobs = []
                for job in jobs:
                    if job.latitude is None or job.longitude is None:
                        continue

                    distance = haversine_miles(user_lat, user_lng, job.latitude, job.longitude)
                    if distance <= max_distance_value:
                        filtered_jobs.append(job)

                jobs = filtered_jobs

        except (TypeError, ValueError):
            pass

    # JobSeeker recommendations (top 3 by skill overlap)
    is_jobseeker = request.user.is_authenticated and hasattr(request.user, "seeker_profile")
    if filter_recommendations and is_jobseeker:
        seeker_skills = _tokenize_keywords(getattr(request.user.seeker_profile, "skills", "") or "")
        if seeker_skills:
            scored = []
            for j in jobs:
                job_skills = _tokenize_keywords(getattr(j, "skills", "") or "")
                score = len(seeker_skills.intersection(job_skills))
                if score > 0:
                    scored.append((score, j))
            scored.sort(key=lambda x: (-x[0], x[1].id))
            top = scored[:3]
            jobs = []
            for score, j in top:
                setattr(j, "match_score", score)
                jobs.append(j)
        else:
            jobs = []

    # pick a default selected job (first in list)
    selected = jobs[0] if jobs else None

    # small JSON blob for click-to-expand (safe to embed)
    jobs_payload = [
        {
            "id": job.id,
            "title": job.title,
            "company": getattr(job.recruiter, "company_name", ""),
            "description": job.description or "",
            "skills": job.skills or "",
            "location": job.location or "",
            "latitude": job.latitude,
            "longitude": job.longitude,
            "salary": job.salary or 0,
            "remote": job.remote,
            "visa_sponsorship": job.visa_sponsorship,
            "already_applied": request.user.is_authenticated and Application.objects.filter(applicant__user=request.user, job=job).exists(),
            "match_score": getattr(job, "match_score", 0),
            "latitude": job.latitude,
            "longitude": job.longitude,
        }
        for job in jobs
    ]
    
    context = {
        "jobs": jobs,
        "selected": selected,
        "selected_applied": jobs_payload[0]["already_applied"] if selected else False,
        "searchQuery": searchQuery,
        "jobs_json": json.dumps(jobs_payload),
        "filter_title": filter_title,
        "filter_description": filter_description,
        "filter_skills": filter_skills,
        "filter_location": filter_location,
        "min_salary": min_salary or "",
        "max_salary": max_salary or "",
        "filter_onsite": filter_onsite,
        "filter_remote": filter_remote,
        "filter_visa": filter_visa,
        "max_distance": max_distance or "",
        "filter_recommendations": filter_recommendations,
        "is_jobseeker": is_jobseeker,
    }
    
    if not request.GET.dict(): # if no filter, set equivalent defaults to help user
        context["filter_title"] = True
        context["filter_description"] = True
        context["filter_skills"] = True
        context["filter_location"] = True
        context["filter_onsite"] = True
        context["filter_remote"] = True        
    
    return render(request, "jobs/index.html", context)

@login_required
def apply(request, job_id):
    if request.method == "POST" and request.POST["note"] != "":
        if Application.objects.filter(applicant__user=request.user, job__id=job_id).exists():
            # if the user has already applied, stay on the same page but display a popup error
            # TODO: maybe a way to update application?
            return redirect("applications.duplicate")
        
        application = Application()
        application.applicant = request.user.seeker_profile # TODO: what if a recruiter applies?
        application.job = get_object_or_404(Job, id=job_id)
        application.note = request.POST["note"]
        application.save()
        return redirect("applications.index")
    else:
        return redirect("jobs.index")

@login_required
def post_job(request):

    # make sure user is recruiter
    if not hasattr(request.user, "recruiter_profile"):
        return redirect("jobs.index")   # change if needed

    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user.recruiter_profile
            job.save()
            return redirect("jobs.index")
    else:
        form = JobForm()

    return render(request, "jobs/post_job.html", {"form": form})

def _require_recruiter(user):
    return hasattr(user, "recruiter_profile")

@login_required
def my_jobs(request):
    if not _require_recruiter(request.user):
        return redirect("jobs_index")

    recruiter = request.user.recruiter_profile
    jobs = Job.objects.filter(recruiter=recruiter).order_by("-id")

    return render(request, "jobs/my_jobs.html", {"jobs": jobs})

@login_required
def edit_job(request, job_id):
    if not _require_recruiter(request.user):
        return redirect("jobs_index")

    recruiter = request.user.recruiter_profile
    job = get_object_or_404(Job, id=job_id, recruiter=recruiter)

    if request.method == "POST":
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect("my_jobs")
    else:
        form = JobForm(instance=job)

    return render(request, "jobs/edit_job.html", {"form": form, "job": job})

@login_required
def delete_job(request, job_id):
    if not _require_recruiter(request.user):
        return redirect("jobs_index")

    recruiter = request.user.recruiter_profile
    job = get_object_or_404(Job, id=job_id, recruiter=recruiter)

    # must be POST to delete
    if request.method == "POST":
        job.delete()
        return redirect("my_jobs")

    # If someone tries GET, just bounce them back
    return redirect("my_jobs")

