from django.contrib import admin
from .models import Company,Application,StatusHistory, Contact


# Register your models here.
admin.site.register(Company)
admin.site.register(Application)
admin.site.register(StatusHistory)
admin.site.register(Contact)


