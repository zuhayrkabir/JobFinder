from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='jobs.index'),
    path('<int:job_id>/apply', views.apply, name='jobs.apply'),
    path("post/", views.post_job, name="post_job"),
    path("my/", views.my_jobs, name="my_jobs"),
    path("edit/<int:job_id>/", views.edit_job, name="edit_job"),
    path("delete/<int:job_id>/", views.delete_job, name="delete_job"),
]
