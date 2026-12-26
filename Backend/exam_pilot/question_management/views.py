from django.shortcuts import get_object_or_404

from rest_framework import authentication, permissions
from rest_framework.generics import CreateAPIView,RetrieveAPIView,UpdateAPIView,DestroyAPIView

from assessment_management.models import Assessment
from question_management.models import Question
from question_management.serializers import QuestionSerializer

from accounts.permission import IsTutor


class QuestionCreateView(CreateAPIView):
    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]
    serializer_class = QuestionSerializer

    def perform_create(self, serializer):
        assessment_id = self.kwargs.get("pk")
        assessment_object = get_object_or_404(Assessment, id=assessment_id)

        serializer.save(assessment=assessment_object)


class QuestionRetrieveUpdateDestroyView(RetrieveAPIView,UpdateAPIView,DestroyAPIView):
    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]
    serializer_class = QuestionSerializer
    queryset = Question.objects.all()
