from django.contrib.auth.models import AbstractUser
from django.db import models

# Creation d'une classe utilisateur: model client
class CustomerUser(AbstractUser):
    is_seller = models.BooleanField('Statut Vendeur', default=False)
    # Ajouter d'autres champs si nécessaire (ex: adresse)