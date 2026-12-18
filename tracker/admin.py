from django.contrib import admin
from .models import Company,Application,StatusHistory


# Register your models here.
admin.site.register(Company)
admin.site.register(Application)
admin.site.register(StatusHistory)


