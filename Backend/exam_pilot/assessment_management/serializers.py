from rest_framework import serializers
from assessment_management.models import Assessment

from question_management.models import Question
from question_management.serializers import QuestionSerializer

from datetime import datetime

class AssessmentSerializer(serializers.ModelSerializer):

    question_count=serializers.SerializerMethodField(read_only=True)
    questions=serializers.SerializerMethodField(read_only=True)
    total_marks = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )
    class Meta:
        model = Assessment
        # fields = "__all__"
        exclude = ["slug"] #include all fields excluding slug
        read_only_fields = [
            "id",
            "slug",
            "tutor",
            "created_at",
            "updated_at",
            "end_time",
            "question_count",
            "questions",
            "total_marks",
        ]

    def get_question_count(self,obj):
        return Question.objects.filter(assessment = obj).count()
    
    def get_questions(self,obj):
        qs = Question.objects.filter(assessment = obj)
        serializer_instance = QuestionSerializer(qs,many=True)
        return serializer_instance.data
        
    
        
        
        return validated_data