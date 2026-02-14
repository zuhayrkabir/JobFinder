from django.shortcuts import render
from django.contrib.auth import login as auth_login, authenticate, logout as auth_logout
from .forms import CustomUserCreationForm, CustomErrorList
from django.shortcuts import redirect
from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from .models import JobSeeker, Recruiter
<<<<<<< HEAD
from .forms import CustomUserCreationForm
=======
from .forms import CustomUserCreationForm, JobSeekerForm, ExperienceFormSet, EducationFormSet, ProjectFormSet, RecruiterForm
from django.http import Http404

>>>>>>> main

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
<<<<<<< HEAD
        
=======

>>>>>>> main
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
        raise Http404("User does not belong to a valid group.")
        # TODO: handle this better, maybe redirect to home with an error message?
        # (when user is neither recruiter nor jobseeker)

@login_required
def jobseeker_profile_edit(request):
    profile, _ = JobSeeker.objects.get_or_create(user=request.user)

    if request.method == "POST":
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

        if (
            form.is_valid()
            and experience_formset.is_valid()
            and education_formset.is_valid()
            and project_formset.is_valid()
        ):
            with transaction.atomic():
                form.save()
                experience_formset.save()
                education_formset.save()
                project_formset.save()

            return redirect("accounts.profile")

    else:
        form = JobSeekerForm(instance=profile)

        experience_formset = ExperienceFormSet(instance=profile, prefix="exp")
        education_formset = EducationFormSet(instance=profile, prefix="edu")
        project_formset = ProjectFormSet(instance=profile, prefix="proj")

    return render(
        request,
        "accounts/jobseeker_profile_edit.html",
        {
            "form": form,
            "profile": profile,
            "experience_formset": experience_formset,
            "education_formset": education_formset,
            "project_formset": project_formset,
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

def applications(request):
    return render(request, 'accounts/applications.html')
