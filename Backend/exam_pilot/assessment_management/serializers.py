from rest_framework.serializers import ModelSerializer
from assessment_management.models import Assessment

class AssessmentSerializer(ModelSerializer):
    class Meta:
        model = Assessment
        fields = "__all__"
        read_only_fields = ["id","slug","trainer","created_at","updated_at"]