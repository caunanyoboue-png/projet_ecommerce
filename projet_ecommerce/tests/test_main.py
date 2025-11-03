import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from products.models import Product, Category
from orders.models import Order
# Importation de Decimal pour les prix: H10
from decimal import Decimal

# On récupère ton modèle utilisateur personnalisé
User = get_user_model()

# ---
# FIXTURES (Données de test réutilisables)
# ---

@pytest.fixture
@pytest.mark.django_db
def customer_user():
    """Crée un utilisateur CLIENT (is_seller=False) pour les tests."""
    return User.objects.create_user(
        username='testclient',
        password='password123',
        is_seller=False 
    )

@pytest.fixture
@pytest.mark.django_db
def seller_user():
    """Crée un utilisateur VENDEUR (is_seller=True) pour les tests."""
    return User.objects.create_user(
        username='testseller',
        password='password123',
        is_seller=True
    )

@pytest.fixture
@pytest.mark.django_db
def category():
    """Crée une catégorie de produit."""
    return Category.objects.create(name='Casques')

@pytest.fixture
@pytest.mark.django_db
def test_product(seller_user, category):
    """Crée un produit de test lié au vendeur."""
    return Product.objects.create(
        seller=seller_user,
        name='Casque Bluetooth Test',
        price=Decimal('45.00'),
        category=category,
        tags='test,pytest'
    )

# ---
# BLOC 1 : Parcours Client & Panier (Priorité Haute)
# ---

# Warning custom_user: to avoid "unused argument" warning in some IDEs
@pytest.mark.django_db
def test_H01_customer_login_success(client, customer_user): # 👈 CORR PYLANCE
    """Test H-01 : Un client existant se connecte avec succès."""
    response = client.post(
        reverse('login'), 
        {'username': 'testclient', 'password': 'password123'}
    )
    assert response.status_code == 302
    assert response.url == reverse('product_list') 

# Warning custom_user: to avoid "unused argument" warning in some IDEs
@pytest.mark.django_db
def test_H02_customer_login_fail(client, customer_user): # 👈 CORR PYLANCE
    """Test H-02 : Échec de connexion (mauvais mot de passe)."""
    response = client.post(
        reverse('login'), 
        {'username': 'testclient', 'password': 'wrongpassword'}
    )
    assert response.status_code == 200
    # Ce test passe car votre login.html affiche bien les non_field_errors
    assert b'Please enter a correct username and password' in response.content

@pytest.mark.django_db
def test_H03_customer_signup(client):
    """Test H-03 : Un visiteur s'inscrit comme nouveau client."""
    
    # ⬇️ ⬇️ CORRECTION H03 ⬇️ ⬇️
    # Utilisation d'un mot de passe plus fort qui passe les validateurs
    strong_password = 'TestPassword123!'
    
    response = client.post(reverse('customer_signup'), {
        'username': 'new_client_signup',
        'email': 'client@test.com',
        'password1': strong_password,
        'password2': strong_password
    })
    
    # Doit maintenant être 302 (Redirection) car le formulaire est valide
    assert response.status_code == 302 
    user = User.objects.get(username='new_client_signup')
    assert user.is_seller == False # type: ignore

@pytest.mark.django_db
def test_H04_guest_checkout_redirects_to_login(client, test_product):
    """Test H-04 : Un visiteur non connecté tente de passer commande."""
    client.get(reverse('add_to_cart', args=[test_product.id]))
    response = client.get(reverse('checkout'))
    
    assert response.status_code == 302
    assert reverse('login') in response.url 

@pytest.mark.django_db
def test_H05_H06_customer_cart_and_checkout(client, customer_user, test_product):
    """Test H-05 & H-06 : Un client ajoute au panier et valide la commande."""
    client.login(username='testclient', password='password123')
    
    response_add = client.get(reverse('add_to_cart', args=[test_product.id]))
    assert response_add.status_code == 302
    assert response_add.url == reverse('cart')
    assert client.session['cart'][str(test_product.id)] == 1
    
    response_checkout = client.post(reverse('checkout')) 
    
    order = Order.objects.get(user=customer_user, items__product=test_product)
    assert order is not None 
    assert response_checkout.status_code == 302
    assert response_checkout.url == reverse('checkout_success', args=[order.id])  # type: ignore
    assert client.session.get('cart') == {} 

# ---
# BLOC 2 : Parcours Vendeur (Priorité Haute)
# ---

@pytest.mark.django_db
def test_H07_seller_signup(client):
    """Test H-07 : Un visiteur s'inscrit comme Vendeur."""
    
    # ⬇️ ⬇️ CORRECTION H07 ⬇️ ⬇️
    # Utilisation d'un mot de passe plus fort
    strong_password = 'TestPassword123!'
    
    response = client.post(reverse('seller_signup'), {
        'username': 'new_seller_signup',
        'email': 'seller@test.com',
        'password1': strong_password,
        'password2': strong_password
    })
    
    # Doit maintenant être 302 (Redirection)
    assert response.status_code == 302
    user = User.objects.get(username='new_seller_signup')
    assert user.is_seller == True  # type: ignore

@pytest.mark.django_db
def test_H08_seller_create_product(client, seller_user, category):
    """Test H-08 : Un vendeur connecté publie un nouveau produit."""
    client.login(username='testseller', password='password123')
    
    response = client.post(reverse('product_create'), {
        'name': 'Nouveau Produit Test',
        'price': 19.99,
        'category': category.id,
        'tags': 'nouveau,test'
    })
    
    assert response.status_code == 302
    assert response.url == reverse('seller_dashboard')
    assert Product.objects.filter(name='Nouveau Produit Test', seller=seller_user).exists()

@pytest.mark.django_db
def test_H09_new_product_visible_to_customer(client, test_product):
    """Test H-09 : Le produit est visible par un client."""
    response = client.get(reverse('product_list'))
    assert response.status_code == 200
    assert bytes(test_product.name, 'utf-8') in response.content

# Warning seller_user: to avoid "unused argument" warning in some IDEs
@pytest.mark.django_db
def test_H10_seller_update_product(client, seller_user, test_product, category):
    """Test H-10 : Le vendeur modifie le prix de son produit."""
    client.login(username='testseller', password='password123')
    
    new_price = Decimal('99.99')
    
    response = client.post(reverse('product_update', args=[test_product.id]), {
        'name': test_product.name,
        'price': new_price,
        'category': category.id,
        'tags': test_product.tags
    })
    
    assert response.status_code == 302
    assert response.url == reverse('seller_dashboard')
    
    test_product.refresh_from_db()
    assert test_product.price == new_price

# ---
# BLOC 3 : Admin & Cas Secondaires (Priorité Moyenne)
# ---

@pytest.mark.django_db
def test_M01_admin_login(admin_client):
    """Test M-01 : L'administrateur se connecte au back-office."""
    response = admin_client.get('/admin/users/customeruser/')
    assert response.status_code == 200

# Warning custom_user: to avoid "unused argument" warning in some IDEs
@pytest.mark.django_db
def test_M06_customer_can_remove_from_cart(client, customer_user, test_product): # 👈 CORR PYLANCE
    """Test M-06 : Un client supprime un article de son panier."""
    client.login(username='testclient', password='password123')
    
    client.get(reverse('add_to_cart', args=[test_product.id]))
    assert client.session['cart'][str(test_product.id)] == 1
    
    response = client.get(reverse('remove_from_cart', args=[test_product.id]))
    assert response.status_code == 302
    assert client.session.get('cart') == {}

# Warning custom_user: to avoid "unused argument" warning in some IDEs
@pytest.mark.django_db
def test_M_New_order_history_page(client, customer_user, test_product):
    """Test (Nouveau) : L'historique des commandes affiche les commandes passées."""
    client.login(username='testclient', password='password123')
    
    client.get(reverse('add_to_cart', args=[test_product.id]))
    response_checkout = client.post(reverse('checkout'))
    
    # Récupérer l'ID de la commande créée
    order_id = response_checkout.url.split('/')[-2]
    
    response = client.get(reverse('orders_history'))
    
    assert response.status_code == 200
    
    # ⬇️ ⬇️ CORRECTION FAILED ⬇️ ⬇️
    # On vérifie que le lien vers la commande (qu'on a vu dans le log) est présent
    link_to_order = f'href="/orders/checkout/succes/{order_id}/"'
    assert bytes(link_to_order, 'utf-8') in response.content
    
    price_as_bytes = bytes(str(test_product.price), 'utf-8')
    assert price_as_bytes in response.content
