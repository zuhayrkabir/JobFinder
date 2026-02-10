from django.shortcuts import render
from django.contrib.auth import login as auth_login, authenticate, logout as auth_logout
from .forms import CustomUserCreationForm, CustomErrorList
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from .models import JobSeeker, Recruiter
from .forms import CustomUserCreationForm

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

def applications(request):
    return render(request, 'accounts/applications.html')
