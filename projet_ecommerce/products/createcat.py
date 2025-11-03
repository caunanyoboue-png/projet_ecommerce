from django.db.models.signals import post_migrate
# Importer le receiver pour connecter le signal. Ici createcat.py
from django.dispatch import receiver
from products.models import Category

# @ post_migrate signal pour créer des catégories par défaut 
# après la migration
@receiver(post_migrate)
def create_default_categories(sender, **kwargs):
    if sender.name == 'products':
        # Débogage: Indiquer que le signal a été reçu
        print("✅ Signal exécuté : création des catégories par défaut")
        # Création des catégories par défaut si elles n'existent pas déjà
        Category.objects.get_or_create(name='Électronique')
        Category.objects.get_or_create(name='Livres')
        Category.objects.get_or_create(name='Maison & Jardin')
        Category.objects.get_or_create(name='Mode & Accessoires')
        Category.objects.get_or_create(name='Vêtements')
