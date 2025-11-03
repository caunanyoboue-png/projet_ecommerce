from django.contrib import admin
from users.models import CustomerUser

# Register your models here.
# Enregistrement du model CustomerUser dans l'admin
admin.site.register(CustomerUser)