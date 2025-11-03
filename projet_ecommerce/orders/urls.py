from django.urls import path
from orders import views

urlpatterns = [
    path('panier/', views.view_cart, name='cart'),
    path('ajouter/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('supprimer/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/succes/<int:order_id>/', views.checkout_success, name='checkout_success'),
    path('mes-commandes/', views.order_history, name='orders_history'),
]