from rest_framework import serializers
from .models import Company,Application

class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id","name","website"]

class ApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields= ["id","company","role","job_url","salary_min","salary_max","source","applied_date","notes","created_at"]
        read_only_fields = ["created_at"]
    
    def validate_company(self,company):
        if company.user!= self.context["request"].user:
            raise serializers.ValidationError("Company not found.")
        return company