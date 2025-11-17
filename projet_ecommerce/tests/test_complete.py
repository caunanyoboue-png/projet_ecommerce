import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from products.models import Product, Category
from orders.models import Order, OrderItem
from decimal import Decimal

# Récupération du modèle utilisateur personnalisé
User = get_user_model()


# ============================================================================
# FIXTURES : Données de Test Réutilisables
# (Correction : Suppression des @pytest.mark.django_db sur les fixtures)
# ============================================================================

@pytest.fixture
def customer_user():
    """
    Crée un utilisateur CLIENT standard pour les tests.
    Ce client représente un acheteur typique sur notre plateforme.
    """
    # Note: Les fixtures qui créent des utilisateurs Django sont
    # automatiquement gérées par pytest-django si elles sont utilisées
    # par des tests marqués avec @pytest.mark.django_db.
    return User.objects.create_user(
        username='testclient',
        email='client@test.com',
        password='password123',
        is_seller=False
    )


@pytest.fixture
def second_customer():
    """
    Un deuxième client pour tester les interactions entre utilisateurs.
    Utile pour vérifier que les paniers et commandes sont bien isolés.
    """
    return User.objects.create_user(
        username='secondclient',
        email='client2@test.com',
        password='password123',
        is_seller=False
    )


@pytest.fixture
def seller_user():
    """
    Crée un utilisateur VENDEUR standard.
    Ce vendeur peut publier et gérer des produits.
    """
    return User.objects.create_user(
        username='testseller',
        email='seller@test.com',
        password='password123',
        is_seller=True
    )


@pytest.fixture
def second_seller():
    """
    Un deuxième vendeur pour tester les permissions croisées.
    Permet de vérifier qu'un vendeur ne peut pas modifier les produits d'un autre.
    """
    return User.objects.create_user(
        username='secondseller',
        email='seller2@test.com',
        password='password123',
        is_seller=True
    )


@pytest.fixture
def category():
    """
    Crée une catégorie de produit standard.
    """
    return Category.objects.create(name='Électronique')


@pytest.fixture
def second_category():
    """
    Une deuxième catégorie pour tester les filtres et la navigation.
    """
    return Category.objects.create(name='Livres')


@pytest.fixture
def test_product(seller_user, category):
    """
    Crée un produit de test standard.
    """
    return Product.objects.create(
        seller=seller_user,
        name='Casque Bluetooth Test',
        price=Decimal('45.00'),
        category=category,
        tags='test,pytest,bluetooth'
    )


@pytest.fixture
def expensive_product(seller_user, category):
    """
    Un produit plus cher pour tester les calculs avec des montants variés.
    """
    return Product.objects.create(
        seller=seller_user,
        name='Ordinateur Portable',
        price=Decimal('999.99'),
        category=category,
        tags='informatique,portable'
    )


@pytest.fixture
def cheap_product(seller_user, category):
    """
    Un produit bon marché pour tester les paniers avec plusieurs articles.
    """
    return Product.objects.create(
        seller=seller_user,
        name='Câble USB',
        price=Decimal('5.99'),
        category=category,
        tags='accessoire,cable'
    )


# ============================================================================
# CATÉGORIE 1 : TESTS UNITAIRES SUR LES MODÈLES
# ============================================================================

@pytest.mark.django_db
class TestProductModel:
    """
    Suite de tests pour le modèle Product.
    On teste ici la logique métier pure, sans interaction avec les vues.
    """

    def test_product_creation_with_valid_data(self, seller_user, category):
        """
        Test basique : peut-on créer un produit avec des données valides ?
        """
        product = Product.objects.create(
            seller=seller_user,
            name='Nouveau Produit',
            price=Decimal('29.99'),
            category=category,
            tags='nouveau,test'
        )

        assert product.id is not None
        assert product.name == 'Nouveau Produit'
        assert product.price == Decimal('29.99')
        assert product.seller == seller_user

    def test_product_price_must_be_positive(self, seller_user, category):
        """
        Règle métier critique : un prix ne peut pas être négatif.
        """
        product = Product(
            seller=seller_user,
            name='Test',
            price=Decimal('-10.00'),
            category=category
        )

        with pytest.raises(ValidationError):
            product.full_clean()

    def test_product_name_cannot_exceed_max_length(self, seller_user, category):
        """
        Test de limite : que se passe-t-il avec un nom trop long ?
        Votre modèle définit max_length=200, donc 201 caractères devraient échouer.
        """
        very_long_name = 'A' * 201  # 201 caractères

        with pytest.raises(ValidationError):
            product = Product(
                seller=seller_user,
                name=very_long_name,
                price=Decimal('10.00'),
                category=category
            )
            product.full_clean()

    def test_product_can_have_tags(self, test_product):
        """
        Les tags permettent de catégoriser finement les produits.
        Vérifions qu'ils sont bien stockés et accessibles.
        """
        assert test_product.tags is not None
        assert 'bluetooth' in test_product.tags

        tags_list = test_product.tags.split(',')
        assert len(tags_list) >= 1

    def test_product_belongs_to_seller(self, test_product, seller_user):
        """
        Relation fondamentale : chaque produit appartient à un vendeur.
        Cette relation est cruciale pour les permissions.
        """
        assert test_product.seller == seller_user
        assert test_product in seller_user.product_set.all()


@pytest.mark.django_db
class TestOrderModel:
    """
    Tests sur le modèle Order.
    Les commandes manipulent de l'argent, donc ces tests sont critiques.
    """

    def test_order_creation_links_to_user(self, customer_user):
        """
        Une commande doit toujours être liée à un utilisateur.
        On ne peut pas avoir de commande "anonyme" en base de données.
        """
        order = Order.objects.create(user=customer_user)

        assert order.id is not None
        assert order.user == customer_user
        assert order.created_at is not None

    def test_order_calculate_total_with_single_item(self, customer_user, test_product):
        """
        Test de calcul simple : 2 × 45€ = 90€
        Si ce test échoue, votre méthode calculate_total() a un bug.
        """
        order = Order.objects.create(user=customer_user)
        OrderItem.objects.create(
            order=order,
            product=test_product,
            quantity=2,
            price=test_product.price
        )

        total = order.calculate_total()
        expected = Decimal('45.00') * 2

        assert total == expected
        assert order.total == expected

    def test_order_calculate_total_with_multiple_different_items(
        self, customer_user, test_product, expensive_product
    ):
        """
        Test plus complexe : plusieurs produits différents dans une commande.
        Simule un vrai panier d'achat avec plusieurs articles.

        Calcul attendu :
        - 1 × Casque (45.00€)
        - 1 × Ordinateur (999.99€)
        = 1044.99€
        """
        order = Order.objects.create(user=customer_user)

        OrderItem.objects.create(
            order=order,
            product=test_product,
            quantity=1,
            price=test_product.price
        )

        OrderItem.objects.create(
            order=order,
            product=expensive_product,
            quantity=1,
            price=expensive_product.price
        )

        total = order.calculate_total()
        expected = Decimal('45.00') + Decimal('999.99')

        assert total == expected

    def test_orderitem_subtotal_calculation(self, customer_user, test_product):
        """
        Chaque OrderItem doit calculer son propre sous-total.
        C'est cette méthode qui est ensuite utilisée par calculate_total().
        """
        order = Order.objects.create(user=customer_user)
        item = OrderItem.objects.create(
            order=order,
            product=test_product,
            quantity=3,
            price=test_product.price
        )

        subtotal = item.subtotal()
        expected = Decimal('45.00') * 3

        assert subtotal == expected


@pytest.mark.django_db
class TestCategoryModel:
    """
    Tests sur le modèle Category.
    Bien que simple, la catégorie est essentielle pour l'organisation du site.
    """

    def test_category_creation(self):
        """
        Test basique : création d'une catégorie.
        """
        category = Category.objects.create(name='Mode')

        assert category.id is not None
        assert category.name == 'Mode'

    def test_category_can_have_multiple_products(self, category, seller_user):
        """
        Une catégorie peut regrouper plusieurs produits.
        Vérifions que la relation one-to-many fonctionne.
        """
        Product.objects.create(
            seller=seller_user,
            name='Produit 1',
            price=Decimal('10.00'),
            category=category
        )

        Product.objects.create(
            seller=seller_user,
            name='Produit 2',
            price=Decimal('20.00'),
            category=category
        )

        products_in_category = Product.objects.filter(category=category)
        assert products_in_category.count() == 2


# ============================================================================
# CATÉGORIE 2 : TESTS D'AUTHENTIFICATION ET PERMISSIONS
# ============================================================================

@pytest.mark.django_db
class TestAuthentication:
    """
    Tests sur le système d'authentification.
    Login, logout, et gestion des sessions.
    """

    def test_customer_login_with_correct_credentials(self, client, customer_user):
        """
        Test H-01 original : connexion réussie avec de bons identifiants.
        """
        response = client.post(reverse('login'), {
            'username': 'testclient',
            'password': 'password123'
        })

        assert response.status_code == 302
        assert response.url == reverse('product_list')

    def test_customer_login_with_wrong_password(self, client, customer_user):
        """
        Test H-02 original : mauvais mot de passe doit être refusé.
        """
        response = client.post(reverse('login'), {
            'username': 'testclient',
            'password': 'wrongpassword'
        })

        assert response.status_code == 200
        assert b'Please enter a correct username and password' in response.content

    def test_customer_signup_creates_non_seller_user(self, client):
        """
        Test H-03 modifié : inscription client avec mot de passe fort.
        """
        response = client.post(reverse('customer_signup'), {
            'username': 'new_customer',
            'email': 'newcustomer@test.com',
            'password1': 'SecurePass123!',
            'password2': 'SecurePass123!'
        })

        assert response.status_code == 302

        user = User.objects.get(username='new_customer')
        assert user.is_seller is False

    def test_seller_signup_creates_seller_user(self, client):
        """
        Test H-07 modifié : inscription vendeur.
        """
        response = client.post(reverse('seller_signup'), {
            'username': 'new_seller',
            'email': 'newseller@test.com',
            'password1': 'SecurePass123!',
            'password2': 'SecurePass123!'
        })

        assert response.status_code == 302

        user = User.objects.get(username='new_seller')
        assert user.is_seller is True

    def test_logout_clears_session(self, client, customer_user):
        """
        La déconnexion doit nettoyer la session utilisateur.
        Crucial pour la sécurité sur les ordinateurs partagés.
        """
        client.login(username='testclient', password='password123')

        # L'utilisateur est connecté
        response = client.get(reverse('product_list'))
        assert response.wsgi_request.user.is_authenticated

        # Déconnexion
        client.get(reverse('logout'))

        # Vérification que l'utilisateur n'est plus connecté
        response = client.get(reverse('product_list'))
        assert not response.wsgi_request.user.is_authenticated


@pytest.mark.django_db
class TestPermissionsAndSecurity:
    """
    Tests de sécurité et permissions.
    Ces tests sont CRITIQUES car ils protègent contre les accès non autorisés.
    """

    def test_customer_cannot_access_seller_dashboard(self, client, customer_user):
        """
        SÉCURITÉ : Un client ne doit PAS pouvoir voir le dashboard vendeur.
        S'il y accède, il pourrait voir les produits d'autres vendeurs.
        """
        client.login(username='testclient', password='password123')
        response = client.get(reverse('seller_dashboard'))

        # Doit être bloqué (403) ou redirigé
        assert response.status_code in [302, 403]

    def test_seller_cannot_modify_another_sellers_product(
        self, client, seller_user, second_seller, category
    ):
        """
        SÉCURITÉ CRITIQUE : Alice vendeur ne peut pas modifier le produit de Bob vendeur.
        Si ce test échoue, c'est une faille de sécurité majeure.
        """
        # Bob (second_seller) crée un produit
        bobs_product = Product.objects.create(
            seller=second_seller,
            name='Produit de Bob',
            price=Decimal('50.00'),
            category=category
        )

        # Alice (seller_user) se connecte
        client.login(username='testseller', password='password123')

        # Alice essaie de modifier le produit de Bob
        response = client.post(reverse('product_update', args=[bobs_product.id]), {
            'name': 'Je hacks le produit de Bob',
            'price': 1.00,
            'category': category.id,
            'tags': 'hack'
        })

        # Doit être refusé
        assert response.status_code in [302, 403, 404]

        # Vérification que le produit n'a PAS été modifié
        bobs_product.refresh_from_db()
        assert bobs_product.name == 'Produit de Bob'
        assert bobs_product.seller == second_seller

    def test_unauthenticated_user_redirected_to_login_for_cart(
        self, client, test_product
    ):
        """
        Test H-04 enrichi : un visiteur non connecté est redirigé.
        """
        response = client.get(reverse('cart'))

        assert response.status_code == 302
        assert reverse('login') in response.url

    def test_customer_can_only_see_their_own_orders(
        self, client, customer_user, second_customer, test_product
    ):
        """
        CONFIDENTIALITÉ : Alice client ne peut pas voir les commandes de Bob client.
        """
        # Alice passe une commande
        client.login(username='testclient', password='password123')
        client.get(reverse('add_to_cart', args=[test_product.id]))
        client.post(reverse('checkout'))

        alice_order = Order.objects.get(user=customer_user)

        # Bob se connecte
        client.login(username='secondclient', password='password123')

        # Bob essaie d'accéder à la commande d'Alice via l'URL directe
        response = client.get(reverse('checkout_success', args=[alice_order.id]))

        # Doit être bloqué
        assert response.status_code in [302, 403, 404]


# ============================================================================
# CATÉGORIE 3 : TESTS DU PARCOURS CLIENT
# ============================================================================

@pytest.mark.django_db
class TestCustomerJourney:
    """
    Tests du parcours client complet : de la navigation à l'achat.
    """

    def test_customer_can_view_product_list(self, client, test_product):
        """
        Test H-09 : les produits sont visibles sur la page principale.
        """
        response = client.get(reverse('product_list'))

        assert response.status_code == 200
        assert bytes(test_product.name, 'utf-8') in response.content

    def test_customer_can_add_product_to_cart(self, client, customer_user, test_product):
        """
        Test H-06 enrichi : ajout au panier.
        """
        client.login(username='testclient', password='password123')

        response = client.get(reverse('add_to_cart', args=[test_product.id]))

        assert response.status_code == 302
        assert str(test_product.id) in client.session['cart']
        assert client.session['cart'][str(test_product.id)] == 1

    def test_adding_same_product_twice_increases_quantity(
        self, client, customer_user, test_product
    ):
        """
        NOUVEAU : cliquer deux fois sur "Ajouter" augmente la quantité.
        Comportement attendu dans un vrai e-commerce.
        """
        client.login(username='testclient', password='password123')

        # Premier ajout
        client.get(reverse('add_to_cart', args=[test_product.id]))
        assert client.session['cart'][str(test_product.id)] == 1

        # Deuxième ajout
        client.get(reverse('add_to_cart', args=[test_product.id]))
        assert client.session['cart'][str(test_product.id)] == 2

    def test_customer_can_remove_from_cart(self, client, customer_user, test_product):
        """
        Test M-06 : retirer un article du panier.
        """
        client.login(username='testclient', password='password123')

        # Ajouter puis retirer
        client.get(reverse('add_to_cart', args=[test_product.id]))
        response = client.get(reverse('remove_from_cart', args=[test_product.id]))

        assert response.status_code == 302
        assert client.session.get('cart') == {}

    def test_customer_checkout_creates_order(self, client, customer_user, test_product):
        """
        Test H-05 enrichi : le checkout crée une commande en base.
        """
        client.login(username='testclient', password='password123')

        # Ajouter au panier
        client.get(reverse('add_to_cart', args=[test_product.id]))

        # Valider
        response = client.post(reverse('checkout'))

        assert response.status_code == 302

        # Vérifier qu'une commande existe
        order = Order.objects.get(user=customer_user)
        assert order is not None
        assert order.items.count() == 1

    def test_checkout_empties_cart(self, client, customer_user, test_product):
        """
        NOUVEAU : après le checkout, le panier doit être vide.
        Sinon, le client pourrait commander deux fois par accident.
        """
        client.login(username='testclient', password='password123')

        client.get(reverse('add_to_cart', args=[test_product.id]))
        client.post(reverse('checkout'))

        # Le panier doit être vide
        assert client.session.get('cart') == {}

    def test_customer_can_view_order_history(self, client, customer_user, test_product):
        """
        Test M-New enrichi : historique des commandes.
        """
        client.login(username='testclient', password='password123')

        # Passer une commande
        client.get(reverse('add_to_cart', args=[test_product.id]))
        client.post(reverse('checkout'))

        # Voir l'historique
        response = client.get(reverse('orders_history'))

        assert response.status_code == 200
        assert bytes(str(test_product.price), 'utf-8') in response.content

    def test_customer_cart_persists_across_requests(
        self, client, customer_user, test_product
    ):
        """
        NOUVEAU : le panier reste entre les pages.
        Utilise les sessions Django pour la persistance.
        """
        client.login(username='testclient', password='password123')

        # Ajouter un produit
        client.get(reverse('add_to_cart', args=[test_product.id]))

        # Naviguer ailleurs puis revenir au panier
        client.get(reverse('product_list'))
        response = client.get(reverse('cart'))

        # Le produit doit toujours être dans le panier
        assert response.status_code == 200
        assert bytes(test_product.name, 'utf-8') in response.content


# ============================================================================
# CATÉGORIE 4 : TESTS DU PARCOURS VENDEUR
# ============================================================================

@pytest.mark.django_db
class TestSellerJourney:
    """
    Tests du parcours vendeur : publication et gestion de produits.
    """

    def test_seller_can_create_product(self, client, seller_user, category):
        """
        Test H-08 : un vendeur peut publier un nouveau produit.
        """
        client.login(username='testseller', password='password123')

        response = client.post(reverse('product_create'), {
            'name': 'Nouveau Produit',
            'price': 19.99,
            'category': category.id,
            'tags': 'nouveau'
        })

        assert response.status_code == 302
        assert Product.objects.filter(
            name='Nouveau Produit',
            seller=seller_user
        ).exists()

    def test_seller_can_update_own_product(self, client, seller_user, test_product, category):
        """
        Test H-10 : un vendeur peut modifier ses propres produits.
        """
        client.login(username='testseller', password='password123')

        new_price = Decimal('99.99')

        response = client.post(reverse('product_update', args=[test_product.id]), {
            'name': test_product.name,
            'price': new_price,
            'category': category.id,
            'tags': test_product.tags
        })

        assert response.status_code == 302

        test_product.refresh_from_db()
        assert test_product.price == new_price

    def test_seller_can_delete_own_product(self, client, seller_user, test_product):
        """
        NOUVEAU : un vendeur peut supprimer ses produits.
        """
        client.login(username='testseller', password='password123')

        product_id = test_product.id

        response = client.post(reverse('product_delete', args=[product_id]))

        assert response.status_code == 302
        assert not Product.objects.filter(id=product_id).exists()

    def test_seller_dashboard_shows_only_own_products(
        self, client, seller_user, second_seller, category
    ):
        """
        NOUVEAU : le dashboard d'un vendeur ne montre que SES produits.
        """
        # Premier vendeur crée un produit
        product1 = Product.objects.create(
            seller=seller_user,
            name='Produit Vendeur 1',
            price=Decimal('10.00'),
            category=category
        )

        # Deuxième vendeur crée un produit
        Product.objects.create(
            seller=second_seller,
            name='Produit Vendeur 2',
            price=Decimal('20.00'),
            category=category
        )

        # Premier vendeur se connecte et voit son dashboard
        client.login(username='testseller', password='password123')
        response = client.get(reverse('seller_dashboard'))

        # Doit voir son produit
        assert bytes(product1.name, 'utf-8') in response.content

        # Ne doit PAS voir le produit de l'autre vendeur
        assert b'Produit Vendeur 2' not in response.content


# ============================================================================
# CATÉGORIE 5 : TESTS DES CALCULS ET TRANSACTIONS
# ============================================================================

@pytest.mark.django_db
class TestMoneyCalculations:
    """
    Tests critiques sur les calculs d'argent.
    Chaque centime compte !
    """

    def test_cart_total_with_multiple_quantities(
        self, client, customer_user, test_product
    ):
        """
        NOUVEAU : vérifier le total du panier avec plusieurs quantités.
        """
        client.login(username='testclient', password='password123')

        # Ajouter 3 fois le même produit
        for _ in range(3):
            client.get(reverse('add_to_cart', args=[test_product.id]))

        response = client.get(reverse('cart'))

        # Le total devrait être 3 × 45.00 = 135.00
        expected_total = test_product.price * 3
        # Utiliser `str` sur le content pour la comparaison de Decimals
        assert str(expected_total) in str(response.content)

    def test_order_total_matches_cart_total(
        self, client, customer_user, test_product, cheap_product
    ):
        """
        NOUVEAU : le total de la commande doit correspondre au panier.
        """
        client.login(username='testclient', password='password123')

        # Ajouter deux produits différents
        client.get(reverse('add_to_cart', args=[test_product.id]))
        client.get(reverse('add_to_cart', args=[cheap_product.id]))

        # Valider
        client.post(reverse('checkout'))

        # Calculer le total attendu
        expected_total = test_product.price + cheap_product.price

        order = Order.objects.get(user=customer_user)
        assert order.total == expected_total

    def test_order_with_expensive_product(
        self, client, customer_user, expensive_product
    ):
        """
        NOUVEAU : test avec un montant élevé (999.99€).
        Vérifie que les calculs fonctionnent avec de grands nombres.
        """
        client.login(username='testclient', password='password123')

        client.get(reverse('add_to_cart', args=[expensive_product.id]))
        client.post(reverse('checkout'))

        order = Order.objects.get(user=customer_user)
        assert order.total == Decimal('999.99')

    def test_decimal_precision_in_calculations(self, customer_user):
        """
        NOUVEAU : les calculs doivent garder 2 décimales exactes.
        Évite les erreurs d'arrondi qui pourraient s'accumuler.
        """
        order = Order.objects.create(user=customer_user)

        # Créer un item avec un prix bizarre
        # La ligne "from products.models import Product, Category" est redondante
        # mais la recréer ici pour le test est acceptable pour l'isolement.
        category = Category.objects.create(name='Test')
        seller = User.objects.create_user(username='s', password='p', is_seller=True)

        product = Product.objects.create(
            seller=seller,
            name='Prix Bizarre',
            price=Decimal('12.33'),
            category=category
        )

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=7,
            price=product.price
        )

        total = order.calculate_total()
        expected = Decimal('12.33') * 7  # = 86.31

        assert total == expected
        assert str(total) == '86.31'  # Vérifie le format


# ============================================================================
# CATÉGORIE 6 : TESTS DES CAS LIMITES
# ============================================================================

@pytest.mark.django_db
class TestEdgeCases:
    """
    Tests des cas limites et situations inhabituelles.
    C'est ici qu'on trouve les bugs cachés !
    """

    def test_checkout_with_empty_cart_is_prevented(self, client, customer_user):
        """
        NOUVEAU : on ne peut pas valider un panier vide.
        """
        client.login(username='testclient', password='password123')

        # Panier vide
        session = client.session
        session['cart'] = {}
        session.save()

        response = client.post(reverse('checkout'))

        # Aucune commande ne devrait être créée
        assert Order.objects.filter(user=customer_user).count() == 0

    def test_adding_nonexistent_product_to_cart(self, client, customer_user):
        """
        NOUVEAU : tenter d'ajouter un produit qui n'existe pas.
        Devrait retourner une erreur 404.
        """
        client.login(username='testclient', password='password123')

        fake_product_id = 99999
        response = client.get(reverse('add_to_cart', args=[fake_product_id]))

        assert response.status_code == 404

    def test_product_with_very_long_tags(self, seller_user, category):
        """
        NOUVEAU : tags extrêmement longs.
        Le modèle limite à 255 caractères.
        """
        # Crée une chaîne de tags d'environ 450 caractères
        long_tags = ','.join(['tag' + str(i) for i in range(100)])

        # Si le modèle Django a une validation de la longueur max du champ tags,
        # cette création devrait lever une exception (probablement une
        # ValidationError ou une exception au niveau de la DB)
        if len(long_tags) > 255:
            with pytest.raises(Exception):
                Product.objects.create(
                    seller=seller_user,
                    name='Test',
                    price=Decimal('10.00'),
                    category=category,
                    tags=long_tags
                )

    def test_multiple_orders_from_same_customer(
        self, client, customer_user, test_product, cheap_product
    ):
        """
        NOUVEAU : un client peut passer plusieurs commandes successives.
        """
        client.login(username='testclient', password='password123')

        # --- Commande 1 ---
        client.get(reverse('add_to_cart', args=[test_product.id]))
        client.post(reverse('checkout'))

        # --- Commande 2 (avec un autre produit) ---
        # Le panier est vide après le premier checkout
        client.get(reverse('add_to_cart', args=[cheap_product.id]))
        client.post(reverse('checkout'))

        # Vérification qu'il y a bien 2 commandes
        assert Order.objects.filter(user=customer_user).count() == 2

        # Vérification des totaux (optionnel, mais bonne pratique)
        orders = Order.objects.filter(user=customer_user).order_by('created_at')
        assert orders[0].total == test_product.price
        assert orders[1].total == cheap_product.price