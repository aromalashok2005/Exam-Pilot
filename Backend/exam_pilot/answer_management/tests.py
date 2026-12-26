from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import User
from answer_management.models import Answer
from assessment_management.models import Assessment
from question_management.models import Question
from submission_management.models import Submission


class TutorSubmissionAnswerListViewTests(TestCase):
    def setUp(self):
        self.tutor = User.objects.create_user(
            username="tutor",
            phone="1000000001",
            role="tutor",
        )
        self.other_tutor = User.objects.create_user(
            username="other-tutor",
            phone="1000000002",
            role="tutor",
        )
        self.student = User.objects.create_user(
            username="student",
            phone="1000000003",
            role="student",
        )
        self.assessment = Assessment.objects.create(
            title="Python Assessment",
            batch="Batch A",
            tutor=self.tutor,
            duration=2,
        )
        self.question = Question.objects.create(
            assessment=self.assessment,
            title="Add two numbers",
        )
        self.submission = Submission.objects.create(
            student=self.student,
            assessment=self.assessment,
        )
        self.answer = Answer.objects.create(
            submission=self.submission,
            question=self.question,
            answer="print(2 + 3)",
        )
        self.url = f"/trainer/submissions/{self.submission.id}/answers/"
        self.client = APIClient()

    def test_assessment_tutor_can_view_submission_answers(self):
        self.submission.status = "completed"
        self.submission.save(update_fields=["status"])
        self.client.force_authenticate(user=self.tutor)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.answer.id)
        self.assertEqual(response.data[0]["answer"], "print(2 + 3)")

    def test_tutor_cannot_view_answers_before_submission_is_completed(self):
        self.client.force_authenticate(user=self.tutor)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 404)

    def test_other_tutor_cannot_view_submission_answers(self):
        self.client.force_authenticate(user=self.other_tutor)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 404)

    def test_student_cannot_view_submission_answers(self):
        self.client.force_authenticate(user=self.student)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)
