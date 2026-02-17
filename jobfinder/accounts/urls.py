from django.urls import path
from . import views

urlpatterns = [
    path('signup', views.signup, name='accounts.signup'),
    path('login/', views.login, name='accounts.login'),
    path('logout/', views.logout, name='accounts.logout'),
    path('profile', views.profile, name='accounts.profile'),
    path('profile/edit/', views.jobseeker_profile_edit, name='accounts.jobseeker_profile_edit'),
    path('profile/recruiter/edit/', views.recruiter_profile_edit, name='accounts.recruiter_profile_edit'),
    path('login', views.login, name='accounts.login'),
    path('logout', views.logout, name='accounts.logout'),
    path("candidates/", views.candidates_index, name="candidates_index"),
    path("candidate/<int:user_id>/", views.candidate_profile, name="candidate_profile"),
    path("filters/save/", views.save_candidate_filter, name="save_candidate_filter"),
    path("filters/use/<int:filter_id>/", views.apply_candidate_filter, name="apply_candidate_filter"),
]
