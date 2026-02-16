from django.urls import path
from . import views

urlpatterns = [
    path('', views.applications, name='applications.index'),
    path('duplicate/', views.duplicate, name='applications.duplicate'),
]
