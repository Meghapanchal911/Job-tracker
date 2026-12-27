import pandas as pd
from django.http import HttpResponse
from django.shortcuts import render
from rest_framework import viewsets
from .models import Company, Application, StatusHistory, Contact,Reminder
from .serializers import CompanySerializer, ApplicationSerializer , ContactSerializer , ReminderSerializer
from .filters import ApplicationFilter
from django.db.models import Count
from rest_framework.decorators import action
from rest_framework.response import Response
from datetime import timedelta
from django.utils import timezone

VALID_STATUSES = [choice[0] for choice in Application.Status.choices]
RESPONSE_STATUSES = ["screening", "interview", "offer", "rejected"]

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
            if application.status == "applied":
                Reminder.objects.create(
                    application= application,
                    due_date = timezone.localdate() + timedelta(days=7),
                    note = "Follow up on your application"
                )

    @action(detail=False, methods=["get"], url_path="export")
    def export_csv(self, request):
        qs = self.filter_queryset(self.get_queryset())

        rows = qs.values(
            "id", "company__name", "role", "status", "job_url",
            "salary_min", "salary_max", "source", "applied_date", "notes",
        )
        df = pd.DataFrame(list(rows))
        df = df.rename(columns={"company__name": "company"})
        if not df.empty:
           df = df.astype({"salary_min": "Int64", "salary_max": "Int64"})


        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="applications.csv"'
        df.to_csv(response, index=False)
        return response
    
    @action(detail=False, methods=["post"], url_path="import")
    def import_csv(self, request):
        file = request.FILES.get("file")
        if not file:
            return Response({"error": "Upload a CSV as 'file'."}, status=400)

        df = pd.read_csv(file)
        df = df.astype(object).where(df.notna(), None)
        created = 0
        errors = []
        skipped = 0

        for index, row in df.iterrows():
            line = index + 2   # +2: header is line 1, and index starts at 0

            company_name = (row.get("company") or "").strip()
            role = (row.get("role") or "").strip()
            status = (row.get("status") or "wishlist").strip().lower()

            if not company_name or not role:
                errors.append({"row": line, "error": "company and role are required"})
                continue
            if status not in VALID_STATUSES:
                errors.append({"row": line, "error": f"invalid status '{status}'"})
                continue
            company = Company.objects.filter(
                user=request.user, name=company_name
            ).first()
            if company is None:
                company = Company.objects.create(
                    user=request.user, name=company_name
                )
            if Application.objects.filter(
                user=request.user,
                company=company,
                role=role,
                applied_date=row.get("applied_date"),
            ).exists():
                skipped += 1
                continue

            application = Application.objects.create(
                user=request.user,
                company=company,
                role=role,
                status=status,
                job_url=row.get("job_url") or "",
                salary_min=int(row["salary_min"]) if row.get("salary_min") is not None else None,
                salary_max=int(row["salary_max"]) if row.get("salary_max") is not None else None,
                source=row.get("source") or "",
                notes=row.get("notes") or "",
            )
            StatusHistory.objects.create(
                application=application, old_status="", new_status=status
            )
            created += 1

        return Response({"created": created, "skipped": skipped, "errors": errors})

    @action(detail=False, methods=["get"])
    def stats(self, request):
        qs = self.get_queryset()
        total = qs.count()
        by_status = dict(
            qs.values_list("status").annotate(n=Count("id"))
        )
        applied = qs.exclude(status="wishlist").count()

        responded = (
            qs.filter(history__new_status__in=RESPONSE_STATUSES)
            .distinct()
            .count()
        )

        if applied >= 1:
            response_rate = round(responded / applied * 100, 1)
        else:
            response_rate = 0

        days = []
        for app in qs.filter(applied_date__isnull=False).distinct():
            first = (
                app.history.filter(new_status__in=RESPONSE_STATUSES)
                .order_by("changed_at")
                .first()
            )
            if first:
                days.append((first.changed_at.date() - app.applied_date).days)

        avg_days = round(sum(days) / len(days), 1) if days else None

        return Response({
            "total": total,
            "by_status": by_status,
            "response_rate": response_rate,
            "avg_days_to_response": avg_days,
        })
class ContactViewSet(viewsets.ModelViewSet):
    serializer_class = ContactSerializer

    def get_queryset(self):
        return Contact.objects.filter(company__user= self.request.user)

class ReminderViewSet(viewsets.ModelViewSet):
    serializer_class = ReminderSerializer
    filterset_fields = ["done","application"]
    
    def get_queryset(self):
        return Reminder.objects.filter(application__user=self.request.user)