from rest_framework.serializers import ModelSerializer

from accounts.models import User,TutorProfile,StudentProfile

class TutorSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "phone", "role"]
        read_only_fields = ["id", "role"]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data, role="tutor")

class TutorProfileSerializer(ModelSerializer):
    class Meta:
        model = TutorProfile
        fields = "__all__"
        read_only_fields = ["id","user","created_at","updated_at"]


class StudentSerializer(ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "phone", "role"]
        read_only_fields = ["id", "role"]
       

    def create(self, validated_data):
        return User.objects.create_user(**validated_data, role="student")


class StudentProfileSerializer(ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = "__all__"
        read_only_fields = ["id", "user", "created_at", "updated_at"]