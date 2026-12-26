from decimal import Decimal

from rest_framework import serializers

from question_management.models import Question


class QuestionSerializer(serializers.ModelSerializer):
    max_marks = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        min_value=Decimal("0.01"),
        required=True,
    )

    class Meta:
        model = Question
        # fields="__all__"
        exclude = ["slug"]
        read_only_fields = [
            "id",
            "assessment",
            "slug",
            "order",
            "created_at",
            "updated_at"
        ]
