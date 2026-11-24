"""
URL configuration for exam_pilot project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from accounts.views import TrainerProfileCreate,TrainerProfileRetrieveUpdateView

from rest_framework.authtoken.views import ObtainAuthToken

from assessment_management.views import AssessmentListCreate,AssessmentRetrieveUpdateDelete


urlpatterns = [
    path('admin/', admin.site.urls),

    #accounts
    path("trainer/signup/",TrainerProfileCreate.as_view()),

    #token
    path("token/",ObtainAuthToken.as_view()),

    #trainer profile
    path("trainer/profile/",TrainerProfileRetrieveUpdateView.as_view()),

    #assessment retrieve
    path("trainer/assessment/",AssessmentListCreate.as_view()),

    #assessment retrieve update delete
    path("trainer/assessment/<int:pk>/",AssessmentRetrieveUpdateDelete.as_view()),
]
