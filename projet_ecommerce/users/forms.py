# Import du module forms de Django pour créer des formulaires
from django import forms
# Import des formulaires d'authentification & de création d'utilisateur de Django
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
# Import du model utilisateur personnalisé
from users.models import CustomerUser

# Formulaire d'inscription pour les vendeurs
class SellerSignUpForm(UserCreationForm):
    class Meta:
        # Le model utilisé pour ce formulaire
        model = CustomerUser
        # Les champs à inclure dans le formulaire
        fields = ['username', 'email']

    # Surcharge de la méthode save pour définir is_seller à True
    def save(self, commit=True):
        # Appel de la méthode save du parent
        user = super().save(commit=False)
        # Définir le statut de l'utilisateur comme vendeur
        user.is_seller = True
        # Sauvegarder l'utilisateur si commit est True
        if commit:
            user.save()
            # On peut également ajouter des actions supplémentaires ici si nécessaire
        # Retourner l'utilisateur créé: Vendeur
        return user
    
# Formulaire de connexion personnalisé: Client ou Vendeur
class CustomLoginForm(AuthenticationForm):
    # champ username
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': "Nom d'utilisateur" 
        }))
    # champ password
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Mot de passe'
        }))
    
# Formulaire d'inscription pour les clients
class CustomerSignUpForm(UserCreationForm):
    class Meta:
        # Le model utilisé pour ce formulaire
        model = CustomerUser
        # Les champs à inclure dans le formulaire
        fields = ['username', 'email']

    # Surcharge de la méthode save pour définir is_seller à False
    def save(self, commit=True):
        # Appel de la méthode save du parent
        user = super().save(commit=False)
        # Définir le statut de l'utilisateur comme client
        user.is_seller = False
        # Sauvegarder l'utilisateur si commit est True
        if commit:
            user.save()
            # On peut également ajouter des actions supplémentaires ici si nécessaire
        # Retourner l'utilisateur créé: Client
        return user