from django.apps import AppConfig

# Configuration de l'application products
class ProductsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'products'

    # Lorsque l'application est prête, importer le module 
    # pour créer les catégories dans create_categorys.py autoatiquement
    def ready(self):
        import products.createcat