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

from accounts.views import (
    StudentProfileRetrieveUpdateView,
    StudentSignupView,
    TutorProfileCreate,
    TutorProfileRetrieveUpdateView,
)

from rest_framework.authtoken.views import ObtainAuthToken

from assessment_management.views import (
    AssessmentListCreate,
    AssessmentRetrieveUpdateDelete,
    StudentAssessmentDetailView,
    StudentAssessmentListView,
)
from question_management.views import QuestionCreateView, QuestionRetrieveUpdateDestroyView
from submission_management.views import (
    SubmissionListCreateView,
    SubmitSubmissionView,
    SubmissionResultView,
    TutorAssessmentSubmissionListView,
)

from answer_management.views import (
    AnswerListCreateView,
    AnswerEvaluationView,
    SubmissionEvaluationView,
    TutorSubmissionAnswerListView,
)


urlpatterns = [
    path('admin/', admin.site.urls),

    #accounts
    path("tutor/signup/",TutorProfileCreate.as_view()),

    #token
    path("token/",ObtainAuthToken.as_view()),

    #trainer profile
    path("tutor/profile/",TutorProfileRetrieveUpdateView.as_view()),

    #student signup
    path("student/signup/",StudentSignupView.as_view()),

    #student profile
    path("student/profile/",StudentProfileRetrieveUpdateView.as_view()),

    #assessment retrieve
    path("tutor/assessment/",AssessmentListCreate.as_view()),

    #assessment retrieve update delete
    path("tutor/assessment/<int:pk>/",AssessmentRetrieveUpdateDelete.as_view()),

    #question create for an assessment
    path("tutor/assessment/<int:pk>/questions/",QuestionCreateView.as_view()),

    #question retrieve update delete
    path("tutor/questions/<int:pk>/",QuestionRetrieveUpdateDestroyView.as_view()),

    #student assessment list and detail (read-only, includes questions)
    path("student/assessments/",StudentAssessmentListView.as_view()),
    path("student/assessments/<int:pk>/",StudentAssessmentDetailView.as_view()),

    #submission create
    path('student/assessment/<int:pk>/submissions/',SubmissionListCreateView.as_view()),

    #submit 
    path('student/submission/<int:pk>/submit/',SubmitSubmissionView.as_view()),

    #result
    path('student/submission/<int:pk>/result/',SubmissionResultView.as_view()),

    #answers
    path('student/submission/<int:submission_id>/question/<int:question_id>/answers/',AnswerListCreateView.as_view()),

    #Tutor views answers for a submission
    path('tutor/submissions/<int:pk>/answers/',TutorSubmissionAnswerListView.as_view()),

    #Tutor views submissions and stats for an assessment
    path('tutor/assessment/<int:pk>/submissions/',TutorAssessmentSubmissionListView.as_view()),

    #Evaluate
    path('tutor/answer/<int:pk>/evaluate/',AnswerEvaluationView.as_view()),

    #AI evaluate all answers of a submission (pk is submission id; overwrites existing marks)
    path('tutor/submissions/<int:pk>/evaluate-ai/',SubmissionEvaluationView.as_view()),
]
