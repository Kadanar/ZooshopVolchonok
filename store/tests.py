from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import date
from .models import Category, Product, Supplier, Client as ClientModel, Employee, Sale, SaleItem


class CategoryModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name='Корм для собак',
            description='Тестовое описание'
        )

    def test_category_str(self):
        self.assertEqual(str(self.category), 'Корм для собак')

    def test_category_name(self):
        self.assertEqual(self.category.name, 'Корм для собак')

    def test_category_description(self):
        self.assertEqual(self.category.description, 'Тестовое описание')


class ProductModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Тестовая категория')
        self.product = Product.objects.create(
            article='TEST-001',
            name='Тестовый товар',
            description='Описание',
            price=10.99,
            stock=50,
            category=self.category
        )

    def test_product_str(self):
        self.assertIn('TEST-001', str(self.product))

    def test_product_price(self):
        self.assertEqual(float(self.product.price), 10.99)

    def test_product_stock(self):
        self.assertEqual(self.product.stock, 50)

    def test_product_category(self):
        self.assertEqual(self.product.category, self.category)


class SupplierModelTest(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(
            name='Тестовый поставщик',
            address='г. Минск, ул. Тестовая, 1',
            phone='+375 (29) 123-45-67',
            email='test@test.com'
        )

    def test_supplier_str(self):
        self.assertEqual(str(self.supplier), 'Тестовый поставщик')

    def test_supplier_phone(self):
        self.assertEqual(self.supplier.phone, '+375 (29) 123-45-67')

    def test_supplier_email(self):
        self.assertEqual(self.supplier.email, 'test@test.com')


class HomeViewTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_home_page_status(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_home_page_template(self):
        response = self.client.get(reverse('home'))
        self.assertTemplateUsed(response, 'store/home.html')

    def test_home_page_contains_text(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Зоомагазин')


class ProductListViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Тестовая категория')
        self.product = Product.objects.create(
            article='TEST-001',
            name='Тестовый товар',
            price=10.99,
            stock=50,
            category=self.category
        )

    def test_product_list_status(self):
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200)

    def test_product_list_template(self):
        response = self.client.get(reverse('product_list'))
        self.assertTemplateUsed(response, 'store/product_list.html')

    def test_product_list_contains_product(self):
        # каталог разбит на страницы, поэтому ищем товар во всех страницах
        response = self.client.get(reverse('product_list'))
        found = False
        for n in response.context['page'].paginator.page_range:
            if 'Тестовый товар' in self.client.get(reverse('product_list'), {'page': n}).content.decode():
                found = True
        self.assertTrue(found)

    def test_product_list_search(self):
        response = self.client.get(reverse('product_list'), {'q': 'Тестовый'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Тестовый товар')

    def test_product_list_filter_by_category(self):
        response = self.client.get(reverse('product_list'), {'category': self.category.pk})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Тестовый товар')


class ProductDetailViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Тестовая категория')
        self.product = Product.objects.create(
            article='TEST-001',
            name='Тестовый товар',
            price=10.99,
            stock=50,
            category=self.category
        )

    def test_product_detail_status(self):
        response = self.client.get(reverse('product_detail', args=[self.product.pk]))
        self.assertEqual(response.status_code, 200)

    def test_product_detail_template(self):
        response = self.client.get(reverse('product_detail', args=[self.product.pk]))
        self.assertTemplateUsed(response, 'store/product_detail.html')

    def test_product_detail_contains_name(self):
        response = self.client.get(reverse('product_detail', args=[self.product.pk]))
        self.assertContains(response, 'Тестовый товар')


class AuthViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            first_name='Тест',
            last_name='Пользователь'
        )

    def test_login_page_status(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_login_success(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)

    def test_login_wrong_password(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'wrongpass'
        })
        self.assertEqual(response.status_code, 200)

    def test_register_page_status(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)

    def test_register_success(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'newpass123!',
            'password2': 'newpass123!',
            'first_name': 'Новый',
            'last_name': 'Пользователь',
            'email': 'new@test.com'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_logout(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 302)


class StaffViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.staff_user = User.objects.create_user(
            username='staffuser',
            password='staffpass123',
            is_staff=True
        )
        self.regular_user = User.objects.create_user(
            username='regularuser',
            password='regularpass123'
        )

    def test_supplier_list_requires_staff(self):
        self.client.login(username='regularuser', password='regularpass123')
        response = self.client.get(reverse('supplier_list'))
        self.assertEqual(response.status_code, 302)

    def test_supplier_list_staff_access(self):
        self.client.login(username='staffuser', password='staffpass123')
        response = self.client.get(reverse('supplier_list'))
        self.assertEqual(response.status_code, 200)

    def test_statistics_requires_staff(self):
        self.client.login(username='regularuser', password='regularpass123')
        response = self.client.get(reverse('statistics'))
        self.assertEqual(response.status_code, 302)

    def test_statistics_staff_access(self):
        self.client.login(username='staffuser', password='staffpass123')
        response = self.client.get(reverse('statistics'))
        self.assertEqual(response.status_code, 200)


class ProductCRUDTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.staff_user = User.objects.create_user(
            username='staffuser',
            password='staffpass123',
            is_staff=True
        )
        self.category = Category.objects.create(name='Тестовая категория')

    def test_product_create_page(self):
        self.client.login(username='staffuser', password='staffpass123')
        response = self.client.get(reverse('product_create'))
        self.assertEqual(response.status_code, 200)

    def test_product_create(self):
        self.client.login(username='staffuser', password='staffpass123')
        response = self.client.post(reverse('product_create'), {
            'article': 'NEW-001',
            'name': 'Новый товар',
            'description': 'Описание',
            'price': '15.99',
            'stock': '10',
            'category': self.category.pk
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Product.objects.filter(article='NEW-001').exists())

    def test_product_update(self):
        self.client.login(username='staffuser', password='staffpass123')
        product = Product.objects.create(
            article='UPD-001',
            name='Старое название',
            price=10.00,
            stock=5,
            category=self.category
        )
        response = self.client.post(
            reverse('product_update', args=[product.pk]), {
                'article': 'UPD-001',
                'name': 'Новое название',
                'price': '20.00',
                'stock': '10',
                'category': self.category.pk
            }
        )
        self.assertEqual(response.status_code, 302)
        product.refresh_from_db()
        self.assertEqual(product.name, 'Новое название')

    def test_product_delete(self):
        self.client.login(username='staffuser', password='staffpass123')
        product = Product.objects.create(
            article='DEL-001',
            name='Удаляемый товар',
            price=10.00,
            stock=5,
            category=self.category
        )
        response = self.client.post(reverse('product_delete', args=[product.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Product.objects.filter(article='DEL-001').exists())

# ===================== Контрольная работа =====================
import datetime as _dt
from unittest import mock
from decimal import Decimal as _D
from .models import Article, FAQ, Contact, Vacancy, Review, PromoCode, Partner


@mock.patch('store.views.get_weather', return_value=None)
@mock.patch('store.views.get_dog_image', return_value='')
class KrPagesTest(TestCase):
    """Новые страницы открываются и показывают данные из БД"""

    def test_pages_status(self, *_):
        for name in ['home', 'about', 'news_list', 'faq', 'contacts', 'privacy', 'vacancies',
                     'reviews', 'promocodes', 'html_demo', 'js_lab', 'cart']:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_seeded_content(self, *_):
        self.assertEqual(Article.objects.count(), 7)
        self.assertTrue(FAQ.objects.exists())
        self.assertTrue(Contact.objects.exists())
        self.assertTrue(Vacancy.objects.exists())
        self.assertTrue(Partner.objects.exists())

    def test_home_shows_latest_article_and_partners(self, *_):
        response = self.client.get(reverse('home'))
        self.assertContains(response, Article.objects.first().title)
        self.assertContains(response, Partner.objects.first().url)

    def test_news_detail(self, *_):
        article = Article.objects.first()
        response = self.client.get(reverse('news_detail', args=[article.pk]))
        self.assertContains(response, article.title)

    def test_promocodes_active_and_archive(self, *_):
        today = _dt.date.today()
        PromoCode.objects.all().delete()
        PromoCode.objects.create(code='NOW', description='a', discount=10,
                                 valid_from=today - _dt.timedelta(days=1), valid_until=today + _dt.timedelta(days=1))
        PromoCode.objects.create(code='OLD', description='b', discount=10,
                                 valid_from=today - _dt.timedelta(days=10), valid_until=today - _dt.timedelta(days=5))
        response = self.client.get(reverse('promocodes'))
        self.assertEqual([p.code for p in response.context['active']], ['NOW'])
        self.assertEqual([p.code for p in response.context['archive']], ['OLD'])


class ReviewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('reviewer', password='pass12345')

    def test_add_review_requires_login(self):
        response = self.client.get(reverse('review_add'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_add_review(self):
        self.client.login(username='reviewer', password='pass12345')
        response = self.client.post(reverse('review_add'), {'rating': 4, 'text': 'Отличный магазин, всё понравилось'})
        self.assertRedirects(response, reverse('reviews'))
        self.assertTrue(Review.objects.filter(user=self.user, rating=4).exists())

    def test_short_review_rejected(self):
        self.client.login(username='reviewer', password='pass12345')
        self.client.post(reverse('review_add'), {'rating': 5, 'text': 'коротко'})
        self.assertFalse(Review.objects.filter(user=self.user).exists())


class CartTest(TestCase):
    def setUp(self):
        self.product = Product.objects.create(article='KR-1', name='Корм КР', price=_D('10.00'), stock=3)
        PromoCode.objects.create(code='TEST20', description='t', discount=20,
                                 valid_from=_dt.date.today(), valid_until=_dt.date.today())

    def test_add_update_remove(self):
        self.client.post(reverse('cart_add', args=[self.product.pk]))
        self.client.post(reverse('cart_update', args=[self.product.pk]), {'action': 'inc'})
        self.assertEqual(self.client.session['cart'], {str(self.product.pk): 2})
        self.client.post(reverse('cart_update', args=[self.product.pk]), {'action': 'dec'})
        self.assertEqual(self.client.session['cart'], {str(self.product.pk): 1})
        self.client.post(reverse('cart_remove', args=[self.product.pk]))
        self.assertEqual(self.client.session['cart'], {})

    def test_stock_limit(self):
        for _ in range(5):
            self.client.post(reverse('cart_add', args=[self.product.pk]))
        self.assertEqual(self.client.session['cart'][str(self.product.pk)], 3)

    def test_checkout_with_promo(self):
        self.client.post(reverse('cart_add', args=[self.product.pk]))
        self.client.post(reverse('cart_add', args=[self.product.pk]))
        response = self.client.get(reverse('checkout'), {'promo': 'test20'})
        self.assertEqual(response.context['to_pay'], _D('16.00'))
        response = self.client.post(reverse('checkout'), {'confirm': '1', 'promo': 'TEST20',
                                                          'name': 'Иван', 'address': 'Минск, ул. Тестовая 1'})
        self.assertRedirects(response, reverse('home'))
        sale = Sale.objects.latest('pk')
        self.assertEqual(sale.total(), _D('16.00'))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)
        self.assertEqual(self.client.session['cart'], {})


class CatalogTreeTest(TestCase):
    """Подкатегории, фильтр по разделу и цене, поиск без учёта регистра"""

    def test_catalog_seeded(self):
        self.assertGreaterEqual(Product.objects.count(), 100)
        balls = Category.objects.get(slug='balls')
        self.assertGreaterEqual(balls.products.count(), 8)
        self.assertEqual(balls.parent.slug, 'toys')

    def test_top_category_includes_children(self):
        toys = Category.objects.get(slug='toys')
        response = self.client.get(reverse('product_list'), {'category': toys.pk})
        expected = Product.objects.filter(category__parent=toys).count()
        self.assertEqual(response.context['total_found'], expected)
        self.assertEqual(len(response.context['subcategories']), toys.children.count())

    def test_search_case_insensitive(self):
        response = self.client.get(reverse('product_list'), {'q': 'мяч'})
        self.assertGreaterEqual(response.context['total_found'], 8)

    def test_price_filter(self):
        response = self.client.get(reverse('product_list'), {'min': '50', 'max': '100'})
        for p in response.context['products']:
            self.assertTrue(50 <= p.price <= 100)

    def test_every_product_has_own_picture(self):
        pictures = list(Product.objects.exclude(picture='').values_list('picture', flat=True))
        self.assertEqual(len(pictures), len(set(pictures)))
        self.assertEqual(Product.objects.filter(picture='').count(), 0)
