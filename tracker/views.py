from django.shortcuts import render
from rest_framework import viewsets
from .models import Company, Application
from .serializers import CompanySerializer, ApplicationSerializer

# Create your views here.
class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class= CompanySerializer

    def get_queryset(self):
        return Company.objects.filter(user=self.request.user)

    def perform_create(self,serializer):
        serializer.save(user=self.request.user)

class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer

    def get_queryset(self):
        return Application.objects.filter(user=self.request.user)

    def perform_create(self,serializer):
        serializer.save(user=self.request.user)
