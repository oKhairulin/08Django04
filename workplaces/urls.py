from django.urls import path
from . import views


app_name = 'workplaces'

urlpatterns = [
    path('', views.workplace_list, name='workplace_list'),
]
