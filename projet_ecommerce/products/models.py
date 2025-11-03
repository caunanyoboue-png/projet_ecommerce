from django.db import models
# Import de settings pour accéder au model de CustomerUser 
from django.conf import settings 

# Creation du model Categorie
class Category(models.Model):
    # Nom de la categorie
    name = models.CharField(max_length=100)
    # ...
    def __str__(self):
        return self.name

# Creation du model Produit
class Product(models.Model):
    # Reference au vendeur (utilisateur)
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    # Nom du produit
    name = models.CharField(max_length=200)
    # Prix du produit
    price = models.DecimalField(max_digits=10, decimal_places=2)
    # Categorie du produit
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    # Pour les "étiquettes", on peut utiliser un champ CharField simple pour stocker des étiquettes séparées par des virgules
    # C'est à dire tricher pour aller vite :
    tags = models.CharField(max_length=255, blank=True, help_text="Séparez les étiquettes par des virgules")