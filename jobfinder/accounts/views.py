from django.shortcuts import render
from django.contrib.auth import login as auth_login, authenticate, logout as auth_logout
from django.shortcuts import redirect
from django.urls import reverse
from .models import CandidateFilter
from django.http import HttpResponseForbidden
from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.http import Http404

from geopy.geocoders import Nominatim

from .models import JobSeeker, Recruiter
from .forms import CustomUserCreationForm, JobSeekerForm, ExperienceFormSet, EducationFormSet, ProjectFormSet, LinkFormSet, RecruiterForm

@login_required
def logout(request):
    auth_logout(request)
    return redirect('home.index')

def login(request):
    template_data = {}
    template_data['title'] = 'Login'
    if request.method == 'GET':
        return render(request, 'accounts/login.html', {'template_data': template_data})
    elif request.method == 'POST':
        user = authenticate(
            request,
            username = request.POST['username'],
            password = request.POST['password']
        )
        if user is None:
            template_data['error'] = 'The email or password is incorrect.'
            return render(request, 'accounts/login.html', {'template_data': template_data})
        else:
            auth_login(request, user)
            return redirect('home.index')

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Check which button was clicked
            role = request.POST.get('role')

            if role == 'recruiter':
                group, _ = Group.objects.get_or_create(name='Recruiter')
                user.groups.add(group)
                Recruiter.objects.create(user=user)
            else:
                group, _ = Group.objects.get_or_create(name='JobSeeker')
                user.groups.add(group)
                JobSeeker.objects.create(user=user)

            return redirect('accounts.login')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'accounts/signup.html', {'form': form})

@login_required
def profile(request):
    is_recruiter = request.user.groups.filter(name='Recruiter').exists()
    is_jobseeker = request.user.groups.filter(name='JobSeeker').exists()
    if is_recruiter:
        # If user is a recruiter, render the recruiter profile page
        profile, _ = Recruiter.objects.get_or_create(user=request.user) # Fetch existing profile or create a new one for the recruiter
        return render(request, 'accounts/recruiter_profile.html', {"profile": profile}) # Render the recruiter profile page with the profile data
    elif is_jobseeker:
        profile, _ = JobSeeker.objects.get_or_create(user=request.user)
        return render(request, 'accounts/jobseeker_profile.html', {"profile": profile})
    else:
        raise Http404("User is neither a Recruiter nor a JobSeeker.")
        # TODO: handle this better, maybe redirect to home with an error message?
        # (when user is neither recruiter nor jobseeker)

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
            profile.latitude = request.POST.get("latitude")
            profile.longitude = request.POST.get("longitude")
            profile.save()
            with transaction.atomic():
                request.user.first_name = first_name_value
                request.user.last_name = last_name_value
                request.user.save(update_fields=["first_name", "last_name"])

                jobseeker = form.save(commit=False)

                location_text = (jobseeker.location or "").strip()
                if location_text:
                    try:
                        geolocator = Nominatim(user_agent="buzzmatch_jobseeker_profile")
                        geo = geolocator.geocode(location_text)
                        if geo:
                            jobseeker.latitude = geo.latitude
                            jobseeker.longitude = geo.longitude
                        else:
                            jobseeker.latitude = None
                            jobseeker.longitude = None
                    except Exception:
                        jobseeker.latitude = None
                        jobseeker.longitude = None
                else:
                    jobseeker.latitude = None
                    jobseeker.longitude = None

                jobseeker.save()
                form.save_m2m()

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




from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from jobs.models import Job
import re
import json


def _tokenize_keywords(text: str) -> set[str]:
    if not text:
        return set()
    tokens = re.findall(r"[A-Za-z0-9\+#\.]+", text.lower())
    stop = {
        "and", "or", "the", "a", "an", "to", "of", "in", "for", "with", "on", "at", "by",
        "is", "are", "be", "as", "from", "this", "that",
    }
    keep_single = {"c", "r"}  # important 1-letter language skills
    return {t for t in tokens if (len(t) > 1 or t in keep_single) and t not in stop}


@login_required
def candidates_index(request):
    # Recruiters only
    recruiter = Recruiter.objects.filter(user=request.user).first()
    if recruiter is None:
        return HttpResponseForbidden("Recruiter only")

    # GET params
    location = request.GET.get("location", "").strip()
    skill = request.GET.get("skill", "").strip()
    project = request.GET.get("project", "").strip()
    recommendation_job_id = request.GET.get("recommendation", "").strip()

    # base queryset
    qs = (
        JobSeeker.objects
        .select_related("user")
        .prefetch_related("projects", "experiences", "education", "links")
    )

    # filters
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

    # Recommendation: list recruiter's jobs; optionally compute top-3 candidates by skill overlap
    recruiter_jobs = Job.objects.filter(recruiter=recruiter).order_by("title")
    selected_job = None
    # If recommendation is active, we attach `match_score` attribute to candidates.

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

    # dropdown options (MVP)
    # locations: unique non-empty locations
    locations = (
        JobSeeker.objects
        .exclude(location__isnull=True)
        .exclude(location__exact="")
        .values_list("location", flat=True)
        .distinct()
        .order_by("location")
    )

    saved_filters = CandidateFilter.objects.filter(recruiter=recruiter).order_by("-created_at")

    # skills dropdown (MVP approach):
    # since skills is TextField, we can’t reliably normalize.
    # For MVP, do a simple “popular skills” list or keep skill as text input.
    popular_skills = ["Python", "Java", "C++", "React", "Django", "SQL"]


    
    
    candidates_payload = [
        {
            "id": c.user.id,
            "name": c.user.get_full_name() or c.user.email,
            "location": c.location or "",
            "latitude": c.latitude,
            "longitude": c.longitude,
            "skills": c.skills or "",
        }
        for c in qs
    ]

    return render(request, "accounts/candidates_index.html", {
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
    })



from django.shortcuts import get_object_or_404, render
from .models import JobSeeker
from django.contrib.auth import get_user_model

User = get_user_model()

def candidate_profile(request, user_id):
    user = get_object_or_404(User, id=user_id, seeker_profile__isnull=False)

    seeker = (
        JobSeeker.objects
        .prefetch_related("experiences", "education", "projects")
        .get(user=user)
    )

    return render(request, "accounts/candidate_profile.html", {
        "candidate": user,
        "seeker": seeker,
    })


from django.db.models import Q
from .models import JobSeeker
from django.contrib.auth.decorators import login_required

@login_required
def save_candidate_filter(request):
    if request.method != "POST":
        return HttpResponseForbidden("POST only")

    # Make sure the user is a recruiter
    try:
        recruiter = request.user.recruiter
    except Exception:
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

    # redirect back to candidates page with the same filters applied
    return redirect(f"{reverse('candidates_index')}?location={location}&skill={skill}&project={project}")

@login_required
def apply_candidate_filter(request, filter_id):
    cf = get_object_or_404(CandidateFilter, id=filter_id)

    recruiter = Recruiter.objects.filter(user=request.user).first()
    if not recruiter or cf.recruiter_id != recruiter.id:
        return HttpResponseForbidden("Not allowed")

    return redirect(
        f"{reverse('candidates_index')}?location={cf.location}&skill={cf.skill}&project={cf.project}"
    )