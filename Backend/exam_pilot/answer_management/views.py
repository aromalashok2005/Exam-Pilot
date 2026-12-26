from rest_framework.generics import CreateAPIView, ListAPIView, UpdateAPIView
from rest_framework import authentication, permissions, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from django.shortcuts import get_object_or_404

from answer_management.models import Answer
from answer_management.serializers import (
    AnswerSerializer,
    AnswerEvaluationSerializer,
    TutorSubmissionAnswerSerializer,
)

from submission_management.models import Submission
from question_management.models import Question
from accounts.permission import IsStudent

from rest_framework.exceptions import PermissionDenied


class AnswerListCreateView(CreateAPIView):

    serializer_class = AnswerSerializer

    authentication_classes = [authentication.TokenAuthentication]

    permission_classes = [IsStudent]

    def get_queryset(self):

        return Answer.objects.filter(
            submission__student=self.request.user
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        submission_obj = get_object_or_404(
            Submission,
            id=self.kwargs.get('submission_id'),
            student=self.request.user
        )

        if submission_obj.status != 'started':
            raise ValidationError("Submission is not open.")

        question_obj = get_object_or_404(
            Question,
            id=self.kwargs.get('question_id'),
            assessment_id=submission_obj.assessment_id
        )

        error_message = submission_obj.assessment.check_submission_window()
        if error_message:
            return Response(
                {"message": error_message},
                status=status.HTTP_400_BAD_REQUEST
            )

        answer_obj, created = Answer.objects.update_or_create(
            submission=submission_obj,
            question=question_obj,
            defaults={"answer": serializer.validated_data["answer"]},
        )
        response_serializer = self.get_serializer(answer_obj)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class TutorSubmissionAnswerListView(ListAPIView):

    serializer_class = TutorSubmissionAnswerSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role != 'tutor':
            raise PermissionDenied("Only tutors can view submission answers.")

        submission = get_object_or_404(
            Submission.objects.filter(
                assessment__tutor=self.request.user,
                status='completed',
            ),
            id=self.kwargs['pk']
        )

        return Answer.objects.filter(
            submission=submission
        ).select_related('question')


class AnswerEvaluationView(UpdateAPIView):

    serializer_class = AnswerEvaluationSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):

        if self.request.user.role != 'tutor':
            raise PermissionDenied("Only tutor can evaluate answers.")

        return Answer.objects.filter(
            submission__assessment__tutor=self.request.user
        )