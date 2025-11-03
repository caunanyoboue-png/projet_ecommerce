# Import des modules nécessaires de Django
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
# Import des formulaires personnalisés
from .forms import SellerSignUpForm, CustomerSignUpForm, CustomLoginForm
from django.http import HttpRequest

# Vue pour l'inscription des vendeurs
def seller_signup(request: HttpRequest):
    if request.method == 'POST':
        # 1. Créer un formulaire AVEC les données POST
        form = SellerSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('seller_dashboard') # Redirection Vendeur
        # 2. Si le formulaire EST INVALIDE, on ne fait rien
        #    et on passe au 'return render' en bas,
        #    qui renverra le formulaire invalide (avec les erreurs)
    else:
        # 3. Si c'est GET, créer un formulaire vide
        form = SellerSignUpForm()
    
    # Renvoyer le template avec le formulaire (soit vide, soit invalide)
    return render(request, 'users/seller_signup.html', {'form': form})

# Vue pour l'inscription des clients
def customer_signup(request: HttpRequest):
    if request.method == 'POST':
        # 1. Créer un formulaire AVEC les données POST
        form = CustomerSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('product_list') # Redirection Client
        # 2. Si le formulaire EST INVALIDE, on passe au 'return render'
    else:
        # 3. Si c'est GET, créer un formulaire vide
        form = CustomerSignUpForm()
    
    # Renvoyer le template avec le formulaire (soit vide, soit invalide)
    return render(request, 'users/customer_signup.html', {'form': form})

# Vue pour la connexion (utilisant votre CustomLoginForm)
def login_view(request: HttpRequest):
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                # Redirection basée sur le rôle
                if user.is_seller: # type: ignore
                    return redirect('seller_dashboard')
                elif user.is_staff: # type: ignore
                    return redirect('admin:index')
                else:
                    return redirect('product_list')
    else:
        form = CustomLoginForm()
    
    return render(request, 'users/login.html', {'form': form})

# Vue pour la déconnexion
def logout_view(request: HttpRequest):
    logout(request)
    return redirect('product_list') # Rediriger vers la liste des produits
