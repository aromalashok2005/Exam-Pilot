from django.test import TestCase

# Create your tests here.
from django.test import TestCase

from accounts.models import User
from assessment_management.models import Assessment
from question_management.models import Question


class QuestionModelTests(TestCase):
    def setUp(self):
        self.trainer = User.objects.create_user(
            username="trainer",
            phone="1234567890",
            role="tutor",
        )
        self.assessment = Assessment.objects.create(
            title="Python Assessment",
            batch="Batch A",
            trainer=self.trainer,
            duration=2,
        )

    def test_questions_are_ordered_automatically(self):
        first = Question.objects.create(
            assessment=self.assessment,
            title="First",
        )
        second = Question.objects.create(
            assessment=self.assessment,
            title="Second",
        )

        self.assertEqual(first.order, 1)
        self.assertEqual(second.order, 2)
