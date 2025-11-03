# Import des modules nécessaires de Django 
from django.shortcuts import render, redirect, get_object_or_404
# Import pour la gestion des utilisateurs authentifiés
from products.models import Product
# Import pour les requêtes HTTP
from django.http import HttpRequest
# Import pour les annotations de type
from typing import Dict, List, Any
# Import pour la gestion des nombres décimaux
from decimal import Decimal
# Import pour la gestion des sessions, via login_required
from django.contrib.auth.decorators import login_required
# Import pour les décorateurs de views basées sur les classes: login_required et autres de Django
from django.utils.decorators import method_decorator
# Import de Order et OrderItem afin de gérer les commandes et les articles de commande
from orders.models import Order, OrderItem

# Creation de views pour la gestion des commandes et du panier

# View pour ajouter un produit au panier
def add_to_cart(request: HttpRequest, product_id: int):
    """
    Ajoute un produit au panier (stocké en session).
    Utilise l'ID du produit comme clé (string) dans le dictionnaire du panier.
    """
    cart: Dict[str, int] = request.session.get('cart', {})
    
    # On utilise toujours des strings pour les clés de session
    product_id_str = str(product_id)
    
    quantity = cart.get(product_id_str, 0)
    cart[product_id_str] = quantity + 1
    
    request.session['cart'] = cart
    return redirect('cart')

# View pour afficher le contenu du panier
def view_cart(request: HttpRequest):
    """
    Affiche le panier en récupérant les produits depuis la BDD.
    """
    cart: Dict[str, int] = request.session.get('cart', {})
    cart_items: List[Dict[str, Any]] = [] # Ce que le template attend
    cart_total = Decimal('0.00')
    product_ids = []

    try:
        # 1. Convertir les clés du panier (strings) en entiers (int)
        #    Nécessaire pour la requête BDD (pk__in)
        product_ids = [int(key) for key in cart.keys()]
    except ValueError:
        # 2. Si le panier est corrompu (ex: clé="abc"), on le vide pour éviter un crash
        request.session['cart'] = {}
        cart = {}

    if product_ids:
        # Récupérer les produits de la BDD
        products = Product.objects.filter(pk__in=product_ids)
        
        for product in products:
            quantity = cart.get(str(product.pk), 0)
            if quantity > 0:
                # Calculer le prix total pour cet article
                total_item_price = product.price * quantity
                
                # On crée un dictionnaire qui correspond exactement 
                # à ce que le template attend (item.product, item.quantity, etc.)
                cart_items.append({
                    'product': product,
                    'quantity': quantity,
                    'get_total_price': total_item_price,
                })
                # On ajoute au total général
                cart_total += total_item_price

    context = {
        'cart_items': cart_items,  # 👈 Variable attendue par le template
        'cart_total': cart_total,  # 👈 Variable attendue par le template
    }
    return render(request, 'orders/cart.html', context)

# View pour retirer un produit du panier
def remove_from_cart(request: HttpRequest, product_id: int):
    """
    Retire un produit du panier (stocké en session).
    """
    cart: Dict[str, int] = request.session.get('cart', {})
    product_id_str = str(product_id)
    
    # pop() retire la clé du dictionnaire si elle existe
    cart.pop(product_id_str, None)
    
    request.session['cart'] = cart
    return redirect('cart')

# View pour le processus de checkout: création de la commande et des articles de commande
# Redirige vers 'login' si non connecté
@login_required(login_url='login')
def checkout(request: HttpRequest):
    """
    Finalise la commande :
    1. Vérifie que l'utilisateur est connecté (géré par @login_required).
    2. Récupère le panier de la session.
    3. Crée les objets Order et OrderItem dans la BDD.
    4. Vide le panier de la session.
    5. Redirige vers une page de succès.
    """
    cart: Dict[str, int] = request.session.get('cart', {})
    if not cart:
        # Si le panier est vide, pas besoin de checker out
        return redirect('cart')

    # Récupérer tous les produits du panier en une seule requête
    products = Product.objects.filter(pk__in=[int(k) for k in cart.keys()])
    
    # 1. Créer la commande principale (Order)
    #    On suppose que request.user est un CustomUser ou un User standard
    order = Order.objects.create(user=request.user) 
    
    # 2. Créer les articles de la commande (OrderItem)
    items_to_create = []
    for product in products:
        quantity = cart[str(product.pk)]
        items_to_create.append(
            OrderItem(
                order=order,
                product=product,
                # Prix au moment de l'achat
                price=product.price,
                quantity=quantity
            )
        )
    
    # Crée tous les articles en une seule requête BDD (efficace)
    OrderItem.objects.bulk_create(items_to_create)
    
    # 3. Vider le panier de la session
    request.session['cart'] = {}
    
    # 4. Rediriger vers une page de succès
    #    On passe l'ID de la commande pour l'afficher sur la page de succès
    return redirect('checkout_success', order_id=order.id) # type: ignore


# VUE POUR PAGE DE SUCCÈS
def checkout_success(request: HttpRequest, order_id: int):
    """
    Affiche une confirmation après un checkout réussi.
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/checkout_success.html', {'order': order})

# VUE POUR L'HISTORIQUE DES COMMANDES

@login_required(login_url='login')
def order_history(request: HttpRequest):
    """
    Affiche l'historique de toutes les commandes
    passées par l'utilisateur connecté.
    """
    # 1. Récupérer les commandes de l'utilisateur, de la plus récente à la plus ancienne
    #    Nous utilisons 'user=request.user' pour la sécurité
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    # 2. Renvoyer le template avec la liste des commandes
    context = {
        'orders': orders
    }
    return render(request, 'orders/orders_history.html', context)