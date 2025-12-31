from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('verify/', views.verify, name='verify'),
    path('unregistered/', views.unregistered, name='unregistered'),
    path('check_eligibility/', views.check_eligibility, name='check_eligibility'),
    path('vote/', views.vote, name='vote'),
    path('results/', views.results, name='results'),
]