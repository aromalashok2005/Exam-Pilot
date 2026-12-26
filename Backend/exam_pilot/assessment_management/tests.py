from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from accounts.models import User
from assessment_management.models import Assessment
from question_management.models import Question


class StudentAssessmentViewsTests(APITestCase):
    def setUp(self):
        self.tutor = User.objects.create_user(
            username="tutor1", password="pwd", phone="1111111111", role="tutor"
        )
        self.student = User.objects.create_user(
            username="student1", password="pwd", phone="2222222222", role="student"
        )
        self.tutor_token = Token.objects.create(user=self.tutor).key
        self.student_token = Token.objects.create(user=self.student).key
        self.assessment = Assessment.objects.create(
            title="Test Assessment", batch="batch1", tutor=self.tutor, duration=60
        )
        self.question = Question.objects.create(
            assessment=self.assessment, title="Q1", description="Desc"
        )

    def test_student_can_list_and_retrieve_with_questions(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.student_token}")

        list_res = self.client.get("/student/assessments/")
        self.assertEqual(list_res.status_code, 200)
        self.assertEqual(len(list_res.data), 1)
        self.assertEqual(list_res.data[0]["question_count"], 1)
        self.assertEqual(list_res.data[0]["questions"][0]["title"], "Q1")

        detail_res = self.client.get(f"/student/assessments/{self.assessment.id}/")
        self.assertEqual(detail_res.status_code, 200)
        self.assertEqual(detail_res.data["questions"][0]["id"], self.question.id)

        self.assertEqual(self.client.post("/student/assessments/", {}).status_code, 405)
        self.assertEqual(
            self.client.delete(f"/student/assessments/{self.assessment.id}/").status_code,
            405,
        )

    def test_permissions(self):
        self.assertEqual(self.client.get("/student/assessments/").status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.tutor_token}")
        self.assertEqual(self.client.get("/student/assessments/").status_code, 403)
        self.assertEqual(
            self.client.get(f"/student/assessments/{self.assessment.id}/").status_code,
            403,
        )
