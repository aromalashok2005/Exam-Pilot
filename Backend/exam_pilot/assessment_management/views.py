from django.shortcuts import render,get_object_or_404

from assessment_management.models import Assessment
from assessment_management.serializers import AssessmentSerializer

from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.views import APIView

from rest_framework.response import Response

from rest_framework import authentication,permissions

from accounts.permission import IsStudent, IsTutor

# Create your views here.

class AssessmentListCreate(APIView):
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[permissions.IsAuthenticated]
   

    def get(self,request):
        qs=Assessment.objects.filter(tutor=self.request.user)
        serializer_instance=AssessmentSerializer(qs,many=True)
        return Response(serializer_instance.data)

    def post(self,request):
        form_data=request.data
        serilaizer_instance=AssessmentSerializer(data=form_data)
        if serilaizer_instance.is_valid():
            serilaizer_instance.save(tutor=request.user)
            return Response(serilaizer_instance.data)
        else:
            return Response(serilaizer_instance.errors)

class AssessmentRetrieveUpdateDelete(APIView):
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[IsTutor]

    def get(self,request,pk):
        qs=get_object_or_404(Assessment,id=pk)
        serializer_instance=AssessmentSerializer(qs)
        return Response(serializer_instance.data)

    def put(self,request,pk=None):
        form_data=request.data
        instance=get_object_or_404(Assessment,id=pk)

        serializer_instance=AssessmentSerializer(data=form_data,instance=instance)

        if serializer_instance.is_valid():
            serializer_instance.save(tutor=request.user)
            return Response(serializer_instance.data)
        else:
            return Response(serializer_instance.errors)

    def delete(self,request,pk):
        instance=get_object_or_404(Assessment,id=pk)
        instance.delete()
        return Response({"messege:deleted"})


class StudentAssessmentListView(ListAPIView):
    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = AssessmentSerializer
    queryset = Assessment.objects.all()


class StudentAssessmentDetailView(RetrieveAPIView):
    authentication_classes = [authentication.TokenAuthentication]
    permission_classes = [IsStudent]
    serializer_class = AssessmentSerializer
    queryset = Assessment.objects.all()