from django.shortcuts import render,get_object_or_404
from django.db.models import Prefetch, Sum
from decimal import Decimal, ROUND_HALF_UP

from rest_framework.generics import ListCreateAPIView,UpdateAPIView
from rest_framework.views import APIView
from rest_framework.response import Response

from django.utils import timezone

from rest_framework import authentication, status

from submission_management.serializers import SubmissionSerializer

from submission_management.models import Submission

from assessment_management.models import Assessment
from answer_management.models import Answer
from accounts.permission import IsStudent, IsTutor

# Create your views here.

class SubmissionListCreateView(ListCreateAPIView):

    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[IsStudent]

    serializer_class=SubmissionSerializer


    def post(self, request, *args, **kwargs):
        assessment_obj = get_object_or_404(
            Assessment,
            id=self.kwargs.get('pk')
        )
        error_message = assessment_obj.check_submission_window()
        if error_message:
            return Response(
                {"message": error_message},
                status=status.HTTP_400_BAD_REQUEST
            )

        if Submission.objects.filter(
            student=request.user,
            assessment=assessment_obj
        ).exists():
            return Response(
                {"message": "submission already exists for this assessment"},
                status=status.HTTP_400_BAD_REQUEST
            )

        return super().post(request, *args, **kwargs)

    def get_queryset(self):

        return Submission.objects.filter(
        student=self.request.user)

    def perform_create(self,serializer):
        assessment_id = self.kwargs.get('pk')

        assessment_obj = get_object_or_404(
            Assessment,
            id=assessment_id
        )

        serializer.save(
            student=self.request.user,
            assessment=assessment_obj
        )

class SubmitSubmissionView(UpdateAPIView):

    serializer_class = SubmissionSerializer

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]

    http_method_names = ['patch']

    def get_queryset(self):
        return Submission.objects.filter(
            student=self.request.user,
            status='started'
        )

    def update(self, request, *args, **kwargs):
        submission = self.get_object()
        error_message = submission.assessment.check_submission_window()
        if error_message:
            return Response(
                {"message": error_message},
                status=status.HTTP_400_BAD_REQUEST
            )

        submission.status = 'completed'
        submission.submitted_at = timezone.now()
        submission.save()
        serializer = self.get_serializer(submission)
        return Response(serializer.data)


class SubmissionResultView(APIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]

    def get(self, request, pk=None):

        submission = get_object_or_404(
            Submission.objects.select_related('assessment'),
            id=pk,
            student=request.user
        )

        answers = Answer.objects.filter(
            submission=submission
        ).select_related('question').order_by('question__order')

        question_count = submission.assessment.questions.count()
        answer_count = answers.count()
        ungraded_count = answers.filter(mark__isnull=True).count()

        result_ready = (
            submission.status == 'completed'
            and answer_count == question_count
            and ungraded_count == 0
        )

        total_marks = answers.aggregate(total=Sum('mark'))['total']

        return Response({
            'submission_id': submission.id,
            'assessment_id': submission.assessment_id,
            'submission_status': submission.status,
            'result_status': 'ready' if result_ready else 'pending',
            'total_possible_marks': str(submission.assessment.total_marks),
            'total_marks': (
                str(total_marks if total_marks is not None else Decimal('0.00'))
                if result_ready else None
            ),
            'answers': [
                {
                    'question_id': answer.question_id,
                    'question_title': answer.question.title,
                    'mark': str(answer.mark) if answer.mark is not None else None,
                    'remark': answer.remark,
                }
                for answer in answers
            ],
        })


def _format_decimal(value):
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


class TutorAssessmentSubmissionListView(APIView):

    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsTutor]

    def get(self, request, pk):
        assessment = get_object_or_404(
            Assessment,
            id=pk,
            tutor=request.user
        )
        question_ids = set(
            assessment.questions.values_list("id", flat=True)
        )
        submissions = list(
            Submission.objects.filter(assessment=assessment)
            .select_related("student")
            .prefetch_related(
                Prefetch(
                    "answers",
                    queryset=Answer.objects.only(
                        "id",
                        "submission_id",
                        "question_id",
                        "mark",
                    ),
                )
            )
            .order_by("id")
        )

        submission_items = []
        evaluated_totals = []

        for submission in submissions:
            answers = list(submission.answers.all())
            answered_question_ids = {
                answer.question_id for answer in answers
            }
            is_fully_evaluated = (
                submission.status == "completed"
                and bool(question_ids)
                and question_ids.issubset(answered_question_ids)
                and all(answer.mark is not None for answer in answers)
            )

            obtained_marks = None
            if is_fully_evaluated:
                earned_total = sum(
                    (
                        answer.mark
                        for answer in answers
                        if answer.question_id in question_ids
                    ),
                    Decimal("0.00"),
                )
                evaluated_totals.append(earned_total)
                obtained_marks = _format_decimal(earned_total)

            submission_items.append({
                "id": submission.id,
                "student": {
                    "id": submission.student.id,
                    "username": submission.student.username,
                    "email": submission.student.email,
                },
                "status": submission.status,
                "started_at": submission.started_at,
                "submitted_at": submission.submitted_at,
                "is_fully_evaluated": is_fully_evaluated,
                "obtained_marks": obtained_marks,
            })

        if evaluated_totals:
            total_evaluated_marks = sum(
                evaluated_totals, Decimal("0.00")
            )
            highest_mark = _format_decimal(max(evaluated_totals))
            lowest_mark = _format_decimal(min(evaluated_totals))
            average_mark = _format_decimal(
                total_evaluated_marks / len(evaluated_totals)
            )
        else:
            highest_mark = None
            lowest_mark = None
            average_mark = None

        return Response({
            "assessment_id": assessment.id,
            "assessment_title": assessment.title,
            "total_possible_marks": _format_decimal(
                assessment.total_marks
            ),
            "summary": {
                "total_submissions": len(submissions),
                "evaluated_submissions": len(evaluated_totals),
                "highest_mark": highest_mark,
                "lowest_mark": lowest_mark,
                "average_mark": average_mark,
            },
            "submissions": submission_items,
        })