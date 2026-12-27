from django.db import models
from django.conf import settings
# Create your models here.

class Company(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    website = models.URLField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "name"], name="unique_company_per_user")
        ]
    def __str__(self):
        return self.name

class Application(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    company = models.ForeignKey(Company,on_delete=models.CASCADE)
    role = models.CharField(max_length=200)
    job_url= models.URLField(blank=True)
    salary_min = models.PositiveIntegerField(blank=True, null=True)
    salary_max = models.PositiveIntegerField(blank=True, null=True)
    source= models.CharField(max_length=100, blank=True)
    applied_date = models.DateField(blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add= True)
    
    class Status(models.TextChoices):
        WISHLIST = "wishlist", "Wishlist"
        APPLIED = "applied", "Applied"
        SCREENING = "screening", "Screening"
        INTERVIEW = "interview", "Interview"
        OFFER = "offer", "Offer"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.WISHLIST)

    def __str__(self):
        return f"{self.role} at {self.company}"

class StatusHistory(models.Model):
    application= models.ForeignKey(Application ,on_delete= models.CASCADE, related_name="history")
    old_status = models.CharField(max_length=20,blank = True)
    new_status = models.CharField(max_length=20)
    changed_at =  models.DateTimeField(auto_now_add= True)

    class Meta:
        ordering = ["-changed_at"]
        
    def __str__(self):
        return f"{self.old_status} -> {self.new_status}"

class Contact(models.Model):
    company = models.ForeignKey(Company,on_delete=models.CASCADE,related_name = "contacts")
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    role = models.CharField(max_length=100,blank=True)

    def __str__(self):
        return self.name

class Reminder(models.Model):
    application =  models.ForeignKey(Application , on_delete=models.CASCADE,related_name= "reminders")
    due_date = models.DateField()
    note = models.CharField(max_length= 255, blank= True)
    done = models.BooleanField(default=False)

    class meta:
        ordering = ["due_date"]

    def __str__(self):
        return f"{self.application} - {self.due_date}"
