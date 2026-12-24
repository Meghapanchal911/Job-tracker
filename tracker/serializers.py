from rest_framework import serializers
from .models import Company,Application,StatusHistory,Contact,Reminder 
from .transitions import ALLOWED_TRANSITIONS

class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id","name","website"]

class StatusHistorySerializer(serializers.ModelSerializer):
    class Meta: 
        model = StatusHistory
        fields = ["old_status", "new_status","changed_at"]

class ApplicationSerializer(serializers.ModelSerializer):
    history = StatusHistorySerializer(many=True, read_only=True)
    class Meta:
        model = Application
        fields= ["id","company","role","job_url","salary_min","salary_max","source","applied_date","notes","created_at","status","history"]
        read_only_fields = ["created_at"]
    
    def validate_company(self,company):
        if company.user!= self.context["request"].user:
            raise serializers.ValidationError("Company not found.")
        return company

    def validate_status(self,new_status):
        if self.instance is None:
            return new_status

        current = self.instance.status

        if new_status == current:
            return new_status

        if new_status not in ALLOWED_TRANSITIONS[current]:
            raise serializers.ValidationError(
                f"Cannot move from {current} to {new_status}."
            )
        return new_status

class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = ["id","company","name","email","role"]
    
    def validate_company(self,company):
        if company.user!= self.context["request"].user:
            raise serializers.ValidationError("Company not found.")
        return company

class ReminderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reminder
        fields = ["id","application","due_date","note","done"]

        def validate_application(self, application):
            if application.user != self.context["request"].user:
                raise serializers.ValidationError("Application not found.")
            return application