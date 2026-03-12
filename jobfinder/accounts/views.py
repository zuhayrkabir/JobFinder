import json
import re

from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.db import transaction
from django.db.models import Q
from django.http import Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from jobs.models import Job

from .forms import (
    CustomUserCreationForm,
    EducationFormSet,
    ExperienceFormSet,
    JobSeekerForm,
    LinkFormSet,
    ProjectFormSet,
    RecruiterForm,
)
from .models import CandidateFilter, JobSeeker, Recruiter

User = get_user_model()


@login_required
def logout(request):
    auth_logout(request)
    return redirect("home.index")


def login(request):
    template_data = {}
    template_data["title"] = "Login"

    if request.method == "GET":
        return render(request, "accounts/login.html", {"template_data": template_data})

    elif request.method == "POST":
        user = authenticate(
            request,
            username=request.POST["username"],
            password=request.POST["password"],
        )
        if user is None:
            template_data["error"] = "The email or password is incorrect."
            return render(request, "accounts/login.html", {"template_data": template_data})
        else:
            auth_login(request, user)
            return redirect("home.index")


def signup(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()

            role = request.POST.get("role")

            if role == "recruiter":
                group, _ = Group.objects.get_or_create(name="Recruiter")
                user.groups.add(group)
                Recruiter.objects.create(user=user)
            else:
                group, _ = Group.objects.get_or_create(name="JobSeeker")
                user.groups.add(group)
                JobSeeker.objects.create(user=user)

            return redirect("accounts.login")
    else:
        form = CustomUserCreationForm()

    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    is_recruiter = request.user.groups.filter(name="Recruiter").exists()
    is_jobseeker = request.user.groups.filter(name="JobSeeker").exists()

    if is_recruiter:
        profile, _ = Recruiter.objects.get_or_create(user=request.user)
        return render(request, "accounts/recruiter_profile.html", {"profile": profile})

    elif is_jobseeker:
        profile, _ = JobSeeker.objects.get_or_create(user=request.user)
        return render(request, "accounts/jobseeker_profile.html", {"profile": profile})

    else:
        raise Http404("User is neither a Recruiter nor a JobSeeker.")


@login_required
def jobseeker_profile_edit(request):
    profile, _ = JobSeeker.objects.get_or_create(user=request.user)
    first_name_value = request.user.first_name or ""
    last_name_value = request.user.last_name or ""

    if request.method == "POST":
        first_name_value = (request.POST.get("first_name") or "").strip()
        last_name_value = (request.POST.get("last_name") or "").strip()

        form = JobSeekerForm(request.POST, instance=profile)

        experience_formset = ExperienceFormSet(
            request.POST, instance=profile, prefix="exp"
        )
        education_formset = EducationFormSet(
            request.POST, instance=profile, prefix="edu"
        )
        project_formset = ProjectFormSet(
            request.POST, instance=profile, prefix="proj"
        )
        link_formset = LinkFormSet(
            request.POST, instance=profile, prefix="link"
        )

        if (
            form.is_valid()
            and experience_formset.is_valid()
            and education_formset.is_valid()
            and project_formset.is_valid()
            and link_formset.is_valid()
        ):
            with transaction.atomic():
                request.user.first_name = first_name_value
                request.user.last_name = last_name_value
                request.user.save(update_fields=["first_name", "last_name"])
                form.save()

                jobseeker = form.save(commit=False)

                lat = request.POST.get("latitude")
                lng = request.POST.get("longitude")

                try:
                    jobseeker.latitude = float(lat) if lat else None
                    jobseeker.longitude = float(lng) if lng else None
                except (TypeError, ValueError):
                    jobseeker.latitude = None
                    jobseeker.longitude = None

                if jobseeker.latitude is not None and jobseeker.longitude is not None:
                    jobseeker.location = f"{jobseeker.latitude:.6f}, {jobseeker.longitude:.6f}"

                jobseeker.save()

                experience_formset.save()
                education_formset.save()
                project_formset.save()
                link_formset.save()

            return redirect("accounts.profile")

    else:
        form = JobSeekerForm(instance=profile)

        experience_formset = ExperienceFormSet(instance=profile, prefix="exp")
        education_formset = EducationFormSet(instance=profile, prefix="edu")
        project_formset = ProjectFormSet(instance=profile, prefix="proj")
        link_formset = LinkFormSet(instance=profile, prefix="link")

    return render(
        request,
        "accounts/jobseeker_profile_edit.html",
        {
            "form": form,
            "profile": profile,
            "experience_formset": experience_formset,
            "education_formset": education_formset,
            "project_formset": project_formset,
            "link_formset": link_formset,
            "first_name_value": first_name_value,
            "last_name_value": last_name_value,
        },
    )


@login_required
def recruiter_profile_edit(request):
    if not request.user.groups.filter(name="Recruiter").exists():
        raise Http404("Recruiter profile edit is only for recruiters.")

    profile, _ = Recruiter.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = RecruiterForm(request.POST)
        if form.is_valid():
            request.user.first_name = form.cleaned_data["first_name"]
            request.user.last_name = form.cleaned_data["last_name"]
            request.user.save()

            profile.company_name = form.cleaned_data["company_name"]
            profile.save()

            return redirect("accounts.profile")
    else:
        form = RecruiterForm(
            initial={
                "first_name": request.user.first_name or "",
                "last_name": request.user.last_name or "",
                "company_name": profile.company_name or "",
            }
        )

    return render(
        request,
        "accounts/recruiter_profile_edit.html",
        {"form": form, "profile": profile},
    )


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


@login_required
def candidates_index(request):
    recruiter = Recruiter.objects.filter(user=request.user).first()
    if recruiter is None:
        return HttpResponseForbidden("Recruiter only")

    location = request.GET.get("location", "").strip()
    skill = request.GET.get("skill", "").strip()
    project = request.GET.get("project", "").strip()
    recommendation_job_id = request.GET.get("recommendation", "").strip()

    qs = (
        JobSeeker.objects
        .select_related("user")
        .prefetch_related("projects", "experiences", "education", "links")
    )

    if location:
        qs = qs.filter(location__icontains=location)

    if skill:
        qs = qs.filter(skills__icontains=skill)

    if project:
        qs = qs.filter(
            Q(projects__title__icontains=project) |
            Q(projects__description__icontains=project)
        )

    qs = qs.distinct()

    recruiter_jobs = Job.objects.filter(recruiter=recruiter).order_by("title")
    selected_job = None

    if recommendation_job_id:
        try:
            selected_job = recruiter_jobs.get(id=recommendation_job_id)
        except Job.DoesNotExist:
            selected_job = None

    if selected_job:
        job_kw = _tokenize_keywords(getattr(selected_job, "skills", "") or "")
        if job_kw:
            scored = []
            for c in qs:
                seeker_kw = _tokenize_keywords(c.skills or "")
                score = len(job_kw.intersection(seeker_kw))
                if score > 0:
                    scored.append((score, c))

            scored.sort(key=lambda x: (-x[0], x[1].user.email))
            top = scored[:3]

            top_candidates = []
            for score, c in top:
                setattr(c, "match_score", score)
                top_candidates.append(c)

            qs = top_candidates
        else:
            qs = []

    locations = (
        JobSeeker.objects
        .exclude(location__isnull=True)
        .exclude(location__exact="")
        .values_list("location", flat=True)
        .distinct()
        .order_by("location")
    )

    saved_filters = CandidateFilter.objects.filter(recruiter=recruiter).order_by("-created_at")
    popular_skills = ["Python", "Java", "C++", "React", "Django", "SQL"]

    candidates_payload = [
        {
            "id": c.user.id,
            "name": (f"{c.user.first_name} {c.user.last_name}".strip() or c.user.email),
            "location": c.location or "",
            "latitude": c.latitude,
            "longitude": c.longitude,
            "skills": c.skills or "",
        }
        for c in qs
    ]

    return render(
        request,
        "accounts/candidates_index.html",
        {
            "candidates": qs,
            "locations": locations,
            "popular_skills": popular_skills,
            "selected_location": location,
            "selected_skill": skill,
            "selected_project": project,
            "saved_filters": saved_filters,
            "jobs": recruiter_jobs,
            "selected_recommendation": recommendation_job_id,
            "selected_job": selected_job,
            "candidates_json": json.dumps(candidates_payload),
        },
    )


def candidate_profile(request, user_id):
    user = get_object_or_404(User, id=user_id, seeker_profile__isnull=False)

    seeker = (
        JobSeeker.objects
        .prefetch_related("experiences", "education", "projects", "links")
        .get(user=user)
    )

    return render(
        request,
        "accounts/candidate_profile.html",
        {
            "candidate": user,
            "seeker": seeker,
        },
    )


@login_required
def save_candidate_filter(request):
    if request.method != "POST":
        return HttpResponseForbidden("POST only")

    recruiter = Recruiter.objects.filter(user=request.user).first()
    if recruiter is None:
        return HttpResponseForbidden("Recruiter only")

    location = (request.POST.get("location") or "").strip()
    skill = (request.POST.get("skill") or "").strip()
    project = (request.POST.get("project") or "").strip()

    CandidateFilter.objects.get_or_create(
        recruiter=recruiter,
        location=location,
        skill=skill,
        project=project,
    )

    return redirect(
        f"{reverse('candidates_index')}?location={location}&skill={skill}&project={project}"
    )


@login_required
def apply_candidate_filter(request, filter_id):
    cf = get_object_or_404(CandidateFilter, id=filter_id)

    recruiter = Recruiter.objects.filter(user=request.user).first()
    if not recruiter or cf.recruiter_id != recruiter.id:
        return HttpResponseForbidden("Not allowed")

    return redirect(
        f"{reverse('candidates_index')}?location={cf.location}&skill={cf.skill}&project={cf.project}"
    )