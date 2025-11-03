# Import des fonctions pour définir les URLs
from django.urls import path
# Import des views du module courant: users
from users import views

urlpatterns = [
    path('inscription-vendeur/', views.seller_signup, name='seller_signup'),
    path('inscription-client/', views.customer_signup, name='customer_signup'), # type: ignore
    path('connexion/', views.login_view, name='login'),
    path('deconnexion/', views.logout_view, name='logout'),
]