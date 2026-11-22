from django.shortcuts import render

from rest_framework.generics import CreateAPIView

from accounts.serializer import TrainerSerializer,TrainerProfileSerializer

from rest_framework.views import APIView

from rest_framework import authentication,permissions

from accounts.models import TrainerProfile

from rest_framework.response import Response
# Create your views here.

class TrainerProfileCreate(CreateAPIView):
    serializer_class=TrainerSerializer

class TrainerProfileRetrieveUpdateView(APIView):
    authentication_classes=[authentication.TokenAuthentication]
    permission_classes=[permissions.IsAuthenticated]

    def get(self,request):
        auth_user=request.user
        qs=TrainerProfile.objects.get(user=auth_user)
        serializer_instance=TrainerProfileSerializer(qs)
        return Response(serializer_instance.data)

    def put(self,request):
        form_data=request.data
        qs=TrainerProfile.objects.get(user=request.user)
        serializer_insance=TrainerProfileSerializer(data=form_data,instance=qs)
        if serializer_insance.is_valid():
            serializer_insance.save()
            return Response(serializer_insance.data)
        else:
            return Response(serializer_insance.errors)