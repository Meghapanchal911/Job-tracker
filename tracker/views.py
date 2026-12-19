from django.shortcuts import render
from rest_framework import viewsets
from .models import Company, Application, StatusHistory
from .serializers import CompanySerializer, ApplicationSerializer
from .filters import ApplicationFilter
# Create your views here.
class CompanyViewSet(viewsets.ModelViewSet):
    serializer_class= CompanySerializer

    def get_queryset(self):
        return Company.objects.filter(user=self.request.user)

    def perform_create(self,serializer):
        serializer.save(user=self.request.user)

class ApplicationViewSet(viewsets.ModelViewSet):
    filterset_class = ApplicationFilter
    search_fields = ["role", "company__name", "notes"]
    ordering_fields = ["applied_date", "created_at", "salary_min"]
    ordering = ["-created_at"]
    serializer_class = ApplicationSerializer

    def get_queryset(self):
        return Application.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        application = serializer.save(user=self.request.user)
        StatusHistory.objects.create(
            application=application,
            old_status="",
            new_status=application.status,
        )

    def perform_update(self,serializer):
        old_status = serializer.instance.status
        application = serializer.save()
        if application.status != old_status:
            StatusHistory.objects.create(
                application=application,
                old_status= old_status,
                new_status= application.status,
            )