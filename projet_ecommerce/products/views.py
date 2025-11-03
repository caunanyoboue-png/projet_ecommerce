# Import des modules pour les views basées sur les classes
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
# Import des mixins pour la gestion des permissions, l'authentification, les redirections etc.
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
# Import pour la gestion des URLs & des redirections
from django.urls import reverse_lazy
# Import du modèle Product
from products.models import Product

# Creation des views basées sur les classes pour la gestion des produits par les vendeurs
# Mixins pour vérifier que l'utilisateur est un vendeur
class SellerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_seller # pyright: ignore[reportAttributeAccessIssue]
    
# View pour afficher le tableau de bord du vendeur avec la liste de ses produits
class SellerDashboardView(LoginRequiredMixin, SellerRequiredMixin, ListView):
    model = Product
    # template_name pour le tableau de bord du vendeur
    template_name = 'products/seller_dashboard.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.filter(seller=self.request.user)

# View pour afficher la liste de tous les produits (publique)
class ProductListView(ListView):
    model = Product
    # template_name pour la liste des produits (publique)
    template_name = 'products/product_list.html'
    context_object_name = 'products'

# View pour afficher le détail d'un produit (publique)
class ProductDetailView(DetailView):
    model = Product
    # template_name pour le détail du produit (publique)
    template_name = 'products/product_detail.html'

# View pour créer un nouveau produit: Vendeurs uniquement
class ProductCreateView(LoginRequiredMixin, SellerRequiredMixin, CreateView):
    model = Product
    # 'description' à ajouter plus tard si nécessaire
    fields = ['name', 'price', 'category', 'tags']
    # template_name pour le formulaire de création de produit: Vendeurs uniquement
    template_name = 'products/product_form.html'
    success_url = reverse_lazy('seller_dashboard')

    def form_valid(self, form):
        form.instance.seller = self.request.user
        return super().form_valid(form)
    
# View pour mettre à jour un produit existant: Vendeurs uniquement
class ProductUpdateView(LoginRequiredMixin, SellerRequiredMixin, UpdateView):
    model = Product
    fields = ['name', 'price', 'category', 'tags']
    # template_name pour le formulaire de modification de produit: Vendeurs uniquement
    template_name = 'products/product_form.html'
    success_url = reverse_lazy('seller_dashboard')

# View pour supprimer un produit: Vendeurs uniquement
class ProductDeleteView(LoginRequiredMixin, SellerRequiredMixin, DeleteView):
    model = Product
    # template_name pour la confirmation de suppression de produit: Vendeurs uniquement
    template_name = 'products/product_confirm_delete.html'
    success_url = reverse_lazy('seller_dashboard')