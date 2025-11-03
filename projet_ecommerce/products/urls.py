# Import des modules pour la configuration des URLs
from django.urls import path
# Import des views pour la gestion des produits par les vendeurs, l'affichage public des produits.
from products.views import SellerDashboardView, ProductListView, ProductDetailView, ProductCreateView, ProductUpdateView, ProductDeleteView

# Definition des URLs pour la gestion des produits par les vendeurs
urlpatterns = [
    path('', ProductListView.as_view(), name='product_list'),
    path('produit/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('mes-produits/', SellerDashboardView.as_view(), name='seller_dashboard'),
    path('mes-produits/nouveau/', ProductCreateView.as_view(), name='product_create'),
    path('mes-produits/<int:pk>/modifier/', ProductUpdateView.as_view(), name='product_update'),
    path('mes-produits/<int:pk>/supprimer/', ProductDeleteView.as_view(), name='product_delete'),
]