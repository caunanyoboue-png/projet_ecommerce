from django.db import models
from django.conf import settings
from products.models import Product
# Importer Decimal pour les calculs monétaires
from decimal import Decimal

# Creation des models pour la gestion des commandes et des articles de commande

# Classe Order pour représenter une commande
# Modèle principal pour la commande
class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    # Utile pour plus tard: Statut de la commande (payée ou non)
    is_paid = models.BooleanField(default=False)

    def __str__(self):
        return f"Commande #{self.id} par {self.user.username}" # type: ignore

    def get_total_cost(self) -> Decimal:
        """Calcule le coût total de cette commande."""
        total = sum(item.get_cost() for item in self.items.all()) # type: ignore ##: ignore
        return total # type: ignore

# Classe OrderItem pour représenter un article dans une commande
# Modèle pour les articles d'une commande
class OrderItem(models.Model):
    # Lie cet article à une commande principale
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    # Lie cet article à un produit spécifique
    product = models.ForeignKey(Product, related_name='order_items', on_delete=models.CASCADE)
    # Prix au moment de la commande
    price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    # Quantité commandée
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return str(self.id) # type: ignore

    def get_cost(self) -> Decimal:
        """Calcule le coût total pour cet article (prix * quantité)."""
        return self.price * self.quantity