import django_filters
from .models import Application 

class ApplicationFilter(django_filters.FilterSet):
    applied_after = django_filters.DateFilter(field_name="applied_date",lookup_expr="gte")
    applied_before = django_filters.DateFilter(field_name="applied_date",lookup_expr="lte")
    salary_min_gte = django_filters.NumberFilter(field_name="salary_min_gte",lookup_expr="gte")

    class Meta:
        model = Application
        fields = ["status", "company"]

