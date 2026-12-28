import logging

from google.genai import errors
from rest_framework.generics import CreateAPIView, ListAPIView, UpdateAPIView
from rest_framework import authentication, permissions, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from django.db import transaction
from django.shortcuts import get_object_or_404

from answer_management.models import Answer
from answer_management.serializers import (
    AnswerSerializer,
    AnswerEvaluationSerializer,
    TutorSubmissionAnswerSerializer,
)
from answer_management.services import evaluate_submission

from submission_management.models import Submission
from question_management.models import Question
from accounts.permission import IsStudent, IsTutor


logger = logging.getLogger(__name__)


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


class SubmissionEvaluationView(APIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]

    def post(self, request, pk):
        submission = get_object_or_404(
            Submission,
            id=pk,
            assessment__tutor=request.user,
            status='completed',
        )

        # Missing answers for skipped questions still need a row and a mark.
        for question in submission.assessment.questions.all():
            Answer.objects.get_or_create(submission=submission, question=question)

        try:
            results = evaluate_submission(submission)
        except ValueError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_502_BAD_GATEWAY
            )
        except errors.APIError as exc:
            logger.warning(
                "AI evaluation failed: %s %s %s", exc.code, exc.status, exc.message
            )
            if exc.code == 503:
                return Response(
                    {"error": "AI evaluation failed due to high demand. Please try again."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            return Response(
                {"error": "AI evaluation failed. Please try again."},
                status=status.HTTP_502_BAD_GATEWAY
            )
        except Exception:
            logger.exception("AI evaluation failed")
            return Response(
                {"error": "AI evaluation failed. Please try again."},
                status=status.HTTP_502_BAD_GATEWAY
            )

        with transaction.atomic():
            for answer in submission.answers.all():
                result = results[answer.question_id]
                answer.mark = result["mark"]
                answer.remark = result["remark"]
                answer.save(update_fields=["mark", "remark", "updated_at"])

        answers = submission.answers.select_related("question").order_by("question__order")
        return Response({
            "message": "Submission evaluated successfully",
            "submission_id": submission.id,
            "answers": [
                {
                    "id": answer.id,
                    "question_id": answer.question_id,
                    "question_title": answer.question.title,
                    "mark": str(answer.mark),
                    "remark": answer.remark,
                }
                for answer in answers
            ],
        })