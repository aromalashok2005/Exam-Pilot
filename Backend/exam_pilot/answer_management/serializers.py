from answer_management.models import Answer
from question_management.models import Question

from rest_framework import serializers

class AnswerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Answer

        fields = '__all__'

        read_only_fields = [
            'id',
            'submission',
            'question',
            'mark',
            'remark',
            'created_at',
            'updated_at'
        ]


class TutorSubmissionQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'order', 'title', 'description', 'max_marks']
        read_only_fields = fields


class TutorSubmissionAnswerSerializer(serializers.ModelSerializer):
    question = TutorSubmissionQuestionSerializer(read_only=True)

    class Meta:
        model = Answer
        fields = [
            'id',
            'submission',
            'question',
            'answer',
            'mark',
            'remark',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields


class AnswerEvaluationSerializer(serializers.ModelSerializer):

    mark = serializers.DecimalField(
        max_digits=6,
        decimal_places=2,
        min_value=0,
        required=True
    )

    remark = serializers.CharField(
        required=False,
        allow_blank=True
    )

    question_title = serializers.CharField(
        source='question.title',
        read_only=True
    )

    class Meta:
        model = Answer
        fields = ['mark', 'remark', 'question_title']

    def validate(self, attrs):
        mark = attrs.get('mark')
        if mark is not None and mark > self.instance.question.max_marks:
            raise serializers.ValidationError({
                "mark": (
                    "Mark cannot exceed the question's maximum marks "
                    f"({self.instance.question.max_marks})."
                )
            })
        return attrs