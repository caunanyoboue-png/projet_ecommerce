from django.contrib import admin
from products.models import Category, Product

# Register your models here.
# Enregistrement des models Category et Product dans l'admin
admin.site.register(Category)
admin.site.register(Product)