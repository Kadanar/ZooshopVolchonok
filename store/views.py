from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
import requests
from django.utils.http import url_has_allowed_host_and_scheme
import logging

from decimal import Decimal
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator

from .models import (Category, Product, Supplier, Sale, SaleItem, Client, Employee,
                     Article, FAQ, Contact, Vacancy, Review, PromoCode, Partner)
from .forms import ProductForm, SupplierForm, ClientForm, SaleForm, ReviewForm

logger = logging.getLogger(__name__)


def _redirect_next(request, default='home'):
    nxt = request.POST.get('next') or request.GET.get('next')
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return redirect(nxt)
    return redirect(default)


def get_dog_image():
    try:
        response = requests.get('https://dog.ceo/api/breeds/image/random', timeout=5)
        data = response.json()
        return data.get('message', '')
    except Exception as e:
        logger.error(f'Dogs API error: {e}')
        return ''


def get_weather(city='Minsk'):
    try:
        api_key = 'bd5e378503939ddaee76f12ad7a97608'
        url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&lang=ru&appid={api_key}'
        response = requests.get(url, timeout=5)
        data = response.json()
        if data.get('cod') == 200:
            return {
                'city': data['name'],
                'temp': round(data['main']['temp']),
                'description': data['weather'][0]['description'],
                'humidity': data['main']['humidity'],
            }
    except Exception as e:
        logger.error(f'Weather API error: {e}')
    return None


BANNERS = [
    {'image': 'img/banners/banner-food.svg', 'url': '/promocodes/',
     'title': 'Скидка 20% на корма по промокоду'},
    {'image': 'img/banners/banner-toys.svg', 'url': '/products/',
     'title': 'Новые игрушки каждую неделю'},
    {'image': 'img/banners/banner-vet.svg', 'url': '/contacts/',
     'title': 'Бесплатная консультация ветеринара'},
]


GALLERY = [
    # (картинка, подпись, пояснение, категория, класс анимации)
    ('img/news/puppy-food.svg', 'Корма для щенков и собак', 'Сухие и влажные корма для любого возраста', 'Корм для собак', 'reveal--left'),
    ('img/news/cat-water.svg', 'Корма для кошек', 'Паучи и сухой корм, в том числе для стерилизованных', 'Корм для кошек', 'reveal--up'),
    ('img/news/new-toys.svg', 'Игрушки', 'Мячи, канаты и дразнилки для активных игр', 'Игрушки', 'reveal--right'),
    ('img/news/scratcher.svg', 'Аксессуары', 'Ошейники, поводки и всё для прогулок', 'Аксессуары', 'reveal--zoom'),
    ('img/news/winter-paws.svg', 'Здоровье и уход', 'Витамины, средства от блох, груминг и гигиена', 'Здоровье и уход', 'reveal--rotate'),
]


def home(request):
    categories = Category.objects.filter(parent__isnull=True)
    cat_ids = {c.name: c.pk for c in categories}
    gallery = [
        {'image': img, 'title': title, 'text': text, 'animation': anim,
         'url': f'/products/?category={cat_ids[cat]}' if cat in cat_ids else '/products/'}
        for img, title, text, cat, anim in GALLERY
    ]
    context = {
        'categories': categories,
        'gallery_top': gallery[:3],
        'gallery_bottom': gallery[3:],
        'banners': BANNERS,
        'products': Product.objects.select_related('category').order_by('-stock')[:8],
        'latest_article': Article.objects.first(),
        'partners': Partner.objects.all(),
        'total_products': Product.objects.count(),
        'total_categories': Category.objects.count(),
        'total_suppliers': Supplier.objects.count(),
        'total_sales': Sale.objects.count(),
        'dog_image': get_dog_image(),
        'weather': get_weather(),
    }
    return render(request, 'store/home.html', context)


def product_list(request):
    products = Product.objects.select_related('category', 'category__parent')
    top_categories = Category.objects.filter(parent__isnull=True).prefetch_related('children')

    # категория: верхняя (вместе с подкатегориями) или подкатегория
    current = None
    category_id = request.GET.get('category')
    if category_id and category_id.isdigit():
        current = Category.objects.filter(pk=category_id).select_related('parent').first()
        if current:
            products = products.filter(category_id__in=current.family_ids())
    top = (current.parent or current) if current else None

    # поиск (несколько вариантов регистра: SQLite сравнивает кириллицу с учётом регистра)
    query = (request.GET.get('q') or '').strip()
    if query:
        cond = Q()
        for variant in {query, query.lower(), query.capitalize()}:
            cond |= Q(name__icontains=variant) | Q(article__icontains=variant) | Q(description__icontains=variant)
        products = products.filter(cond)

    # фильтр по цене
    price_min, price_max = request.GET.get('min', ''), request.GET.get('max', '')
    try:
        if price_min:
            products = products.filter(price__gte=Decimal(price_min))
        if price_max:
            products = products.filter(price__lte=Decimal(price_max))
    except Exception:
        messages.error(request, 'Неверно указан диапазон цен.')

    sort = request.GET.get('sort', 'name')
    if sort in ['name', '-name', 'price', '-price']:
        products = products.order_by(sort)

    paginator = Paginator(products, 24)
    page = paginator.get_page(request.GET.get('page'))
    params = request.GET.copy()
    params.pop('page', None)

    context = {
        'products': page.object_list,
        'page': page,
        'total_found': paginator.count,
        'params': params.urlencode(),
        'categories': top_categories,
        'current': current,
        'top': top,
        'subcategories': top.children.all() if top else [],
        'selected_category': category_id,
        'query': query,
        'price_min': price_min,
        'price_max': price_max,
        'sort': sort,
    }
    return render(request, 'store/product_list.html', context)


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/product_detail.html', {'product': product})


def category_list(request):
    categories = Category.objects.filter(parent__isnull=True).prefetch_related('children')
    return render(request, 'store/category_list.html', {'categories': categories})


@login_required
def cabinet(request):
    try:
        client = request.user.client
        sales = Sale.objects.filter(client=client).order_by('-date')
        context = {'client': client, 'sales': sales}
    except Client.DoesNotExist:
        context = {}
    return render(request, 'store/cabinet.html', context)


@login_required
def statistics(request):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещён.')
        return redirect('home')

    sales = Sale.objects.all()
    sale_totals = [s.total() for s in sales]

    category_stats = Product.objects.values('category__name').annotate(count=Count('id')).order_by('-count')

    context = {
        'total_sales': len(sale_totals),
        'total_revenue': sum(sale_totals),
        'avg_sale': round(sum(sale_totals) / len(sale_totals), 2) if sale_totals else 0,
        'products': Product.objects.select_related('category').order_by('name'),
        'category_stats': category_stats,
    }
    return render(request, 'store/statistics.html', context)


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')

        if password1 != password2:
            messages.error(request, 'Пароли не совпадают.')
            return render(request, 'store/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Пользователь с таким именем уже существует.')
            return render(request, 'store/register.html')

        user = User.objects.create_user(
            username=username,
            password=password1,
            first_name=first_name,
            last_name=last_name,
            email=email,
        )
        login(request, user)
        messages.success(request, 'Регистрация прошла успешно!')
        return _redirect_next(request)

    return render(request, 'store/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return _redirect_next(request)
        else:
            messages.error(request, 'Неверный логин или пароль.')
    return render(request, 'store/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'Вы вышли из системы.')
    return redirect('home')


# ===== CRUD для товаров =====

@login_required
def product_create(request):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещён.')
        return redirect('product_list')
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Товар успешно добавлен!')
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'store/product_form.html', {'form': form, 'title': 'Добавить товар'})


@login_required
def product_update(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещён.')
        return redirect('product_list')
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Товар успешно обновлён!')
            return redirect('product_detail', pk=pk)
    else:
        form = ProductForm(instance=product)
    return render(request, 'store/product_form.html', {'form': form, 'title': 'Редактировать товар'})


@login_required
def product_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещён.')
        return redirect('product_list')
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Товар успешно удалён!')
        return redirect('product_list')
    return render(request, 'store/product_confirm_delete.html', {'product': product})


# ===== CRUD для поставщиков =====

@login_required
def supplier_list(request):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещён.')
        return redirect('home')
    suppliers = Supplier.objects.all()
    return render(request, 'store/supplier_list.html', {'suppliers': suppliers})


@login_required
def supplier_create(request):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещён.')
        return redirect('home')
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Поставщик успешно добавлен!')
            return redirect('supplier_list')
    else:
        form = SupplierForm()
    return render(request, 'store/supplier_form.html', {'form': form, 'title': 'Добавить поставщика'})


@login_required
def supplier_update(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещён.')
        return redirect('home')
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            messages.success(request, 'Поставщик успешно обновлён!')
            return redirect('supplier_list')
    else:
        form = SupplierForm(instance=supplier)
    return render(request, 'store/supplier_form.html', {'form': form, 'title': 'Редактировать поставщика'})


@login_required
def supplier_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещён.')
        return redirect('home')
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        supplier.delete()
        messages.success(request, 'Поставщик успешно удалён!')
        return redirect('supplier_list')
    return render(request, 'store/supplier_confirm_delete.html', {'supplier': supplier})


# ===================== Контрольная работа: новые страницы =====================

def about(request):
    history = [
        (2019, 'Зимой спасён волчонок с перебитой лапой — с него всё и началось. Весной открыт первый магазин на ул. Сурганова.'),
        (2020, 'При магазине появилась ветеринарная клиника: лечим питомцев покупателей и подобранных животных.'),
        (2021, 'Открыт приют за городом. Первые жильцы — 12 собак, 9 кошек и ёжик по имени Колючка.'),
        (2022, 'Запущена программа «Второй шанс»: часть выручки магазина идёт на содержание и лечение подопечных приюта.'),
        (2023, 'В приюте построены вольеры для диких животных: лис, зайцев, сов и косуль, которые после лечения возвращаются в лес.'),
        (2024, 'Получен сертификат «Лучший зоомагазин года». Сотый подопечный приюта нашёл новый дом.'),
        (2025, 'Открыты пункты выдачи в Гродно, Бресте и Витебске, проведены первые дни открытых дверей в приюте.'),
        (2026, 'Уже более 300 животных обрели семью. Каждый имеет право на второй шанс.'),
    ]
    return render(request, 'store/about.html', {'history': history})


def news_list(request):
    return render(request, 'store/news_list.html', {'articles': Article.objects.all()})


def news_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    others = Article.objects.exclude(pk=pk)[:3]
    return render(request, 'store/news_detail.html', {'article': article, 'others': others})


def faq(request):
    return render(request, 'store/faq.html', {'items': FAQ.objects.all()})


def contacts(request):
    return render(request, 'store/contacts.html', {'contacts': Contact.objects.all()})


def privacy(request):
    return render(request, 'store/privacy.html')


def vacancies(request):
    return render(request, 'store/vacancies.html', {'vacancies': Vacancy.objects.all()})


def reviews(request):
    items = Review.objects.select_related('user')
    ratings = [r.rating for r in items]
    context = {
        'reviews': items,
        'avg_rating': round(sum(ratings) / len(ratings), 1) if ratings else None,
        'form': ReviewForm() if request.user.is_authenticated else None,
    }
    return render(request, 'store/reviews.html', context)


@login_required
def review_add(request):
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.save()
            messages.success(request, 'Спасибо! Ваш отзыв опубликован.')
            return redirect('reviews')
    else:
        form = ReviewForm()
    return render(request, 'store/review_form.html', {'form': form})


def promocodes(request):
    today = timezone.localdate()
    codes = PromoCode.objects.all()
    context = {
        'active': [c for c in codes if c.valid_from <= today <= c.valid_until],
        'upcoming': [c for c in codes if c.valid_from > today],
        'archive': [c for c in codes if c.valid_until < today],
    }
    return render(request, 'store/promocodes.html', context)


def html_demo(request):
    return render(request, 'store/html_demo.html')


def js_lab(request):
    return render(request, 'store/js_lab.html')


# ===================== Корзина и оплата (доп. задание) =====================

def _get_cart(request):
    cart = request.session.get('cart', {})
    return cart if isinstance(cart, dict) else {}


def _cart_items(cart):
    products = Product.objects.in_bulk([int(pk) for pk in cart.keys()])
    items, total = [], Decimal('0')
    for pk, qty in cart.items():
        product = products.get(int(pk))
        if product:
            subtotal = product.price * qty
            total += subtotal
            items.append({'product': product, 'qty': qty, 'subtotal': subtotal})
    return items, total


def _active_promos():
    today = timezone.localdate()
    return {p.code.upper(): p.discount for p in PromoCode.objects.all()
            if p.valid_from <= today <= p.valid_until}


def cart_view(request):
    items, total = _cart_items(_get_cart(request))
    return render(request, 'store/cart.html', {
        'items': items, 'total': total, 'promos': _active_promos(),
    })


@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = _get_cart(request)
    qty = cart.get(str(pk), 0) + 1
    if qty > product.stock:
        messages.error(request, f'На складе только {product.stock} шт. товара «{product.name}».')
    else:
        cart[str(pk)] = qty
        request.session['cart'] = cart
        messages.success(request, f'«{product.name}» добавлен в корзину.')
    return redirect(request.POST.get('next') or 'cart')


@require_POST
def cart_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = _get_cart(request)
    qty = cart.get(str(pk), 0)
    action = request.POST.get('action')
    if action == 'inc':
        if qty + 1 > product.stock:
            messages.error(request, f'На складе только {product.stock} шт.')
        else:
            qty += 1
    elif action == 'dec':
        qty -= 1
    if qty > 0:
        cart[str(pk)] = qty
    else:
        cart.pop(str(pk), None)
    request.session['cart'] = cart
    return redirect('cart')


@require_POST
def cart_remove(request, pk):
    cart = _get_cart(request)
    cart.pop(str(pk), None)
    request.session['cart'] = cart
    messages.success(request, 'Товар удалён из корзины.')
    return redirect('cart')


def checkout(request):
    cart = _get_cart(request)
    items, total = _cart_items(cart)
    if not items:
        messages.error(request, 'Корзина пуста.')
        return redirect('cart')

    promos = _active_promos()
    code = (request.POST.get('promo') or request.GET.get('promo') or '').strip().upper()
    discount = promos.get(code, 0)
    if code and not discount:
        messages.error(request, f'Промокод «{code}» недействителен.')
        code = ''
    to_pay = (total * (100 - discount) / 100).quantize(Decimal('0.01'))

    if request.method == 'POST' and request.POST.get('confirm') == '1':
        name = request.POST.get('name', '').strip()
        address = request.POST.get('address', '').strip()
        if len(name) < 2 or len(address) < 5:
            messages.error(request, 'Укажите имя получателя и адрес доставки.')
        else:
            client = getattr(request.user, 'client', None) if request.user.is_authenticated else None
            sale = Sale.objects.create(client=client)
            for item in items:
                price = (item['product'].price * (100 - discount) / 100).quantize(Decimal('0.01'))
                SaleItem.objects.create(sale=sale, product=item['product'],
                                        quantity=item['qty'], price=price)
                item['product'].stock -= item['qty']
                item['product'].save(update_fields=['stock'])
            request.session['cart'] = {}
            messages.success(request, f'Заказ №{sale.pk} оплачен. Сумма: {to_pay} руб. Спасибо!')
            return redirect('home')

    return render(request, 'store/checkout.html', {
        'items': items, 'total': total, 'code': code,
        'discount': discount, 'to_pay': to_pay,
    })
