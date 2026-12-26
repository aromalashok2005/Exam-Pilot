from django.shortcuts import get_object_or_404

from rest_framework.generics import CreateAPIView

from accounts.serializer import StudentProfileSerializer,StudentSerializer,TutorProfileSerializer,TutorSerializer


from rest_framework.views import APIView

from rest_framework import authentication, permissions, status

from accounts.models import StudentProfile, TutorProfile

from rest_framework.response import Response
from accounts.permission import IsStudent
# Create your views here.

class TutorProfileCreate(CreateAPIView):
    serializer_class=TutorSerializer


class StudentSignupView(CreateAPIView):
    serializer_class = StudentSerializer
    permission_classes = [permissions.AllowAny]


class TutorProfileRetrieveUpdateView(APIView):
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[permissions.IsAuthenticated]

    def get(self,request):
        auth_user=request.user
        qs=TutorProfile.objects.get(user=auth_user)
        serializer_instance=TutorProfileSerializer(qs)
        return Response(serializer_instance.data)

    def put(self,request):
        form_data=request.data
        qs=TutorProfile.objects.get(user=request.user)
        serializer_insance=TutorProfileSerializer(data=form_data,instance=qs)
        if serializer_insance.is_valid():
            serializer_insance.save()
            return Response(serializer_insance.data)
        else:
            return Response(serializer_insance.errors)


class StudentProfileRetrieveUpdateView(APIView):
    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]

    def get(self, request):
        profile = get_object_or_404(StudentProfile, user=request.user)
        serializer = StudentProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request):
        profile = get_object_or_404(StudentProfile, user=request.user)
        serializer = StudentProfileSerializer(
            instance=profile,
            data=request.data
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        else:
            return Response(serializer.errors)