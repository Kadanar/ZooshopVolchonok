from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.utils import timezone


phone_validator = RegexValidator(
    regex=r'^\+375 \(29\) \d{3}-\d{2}-\d{2}$',
    message='Номер телефона должен быть в формате +375 (29) XXX-XX-XX'
)


class Category(models.Model):
    """Категория товара"""
    name = models.CharField(max_length=100, verbose_name='Название')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                               related_name='children', verbose_name='Родительская категория')
    slug = models.SlugField(max_length=60, blank=True, verbose_name='Код (для картинки)')
    order = models.PositiveSmallIntegerField(default=0, verbose_name='Порядок')
    description = models.TextField(blank=True, verbose_name='Описание')
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name='Изображение')
    image_url = models.URLField(blank=True, null=True, verbose_name='URL изображения')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['order', 'name']

    def __str__(self):
        return f'{self.parent.name} → {self.name}' if self.parent_id else self.name

    def family_ids(self):
        """id категории и всех её подкатегорий"""
        return [self.pk] + list(self.children.values_list('pk', flat=True))

    def get_image(self):
        if self.image:
            return self.image.url
        elif self.image_url:
            return self.image_url
        return None

    def static_image(self):
        """Картинка категории из static (сгенерированная SVG)"""
        if self.slug:
            return static_url(f'img/categories/{self.slug}.svg')
        if self.name in CATEGORY_IMAGES:
            return static_url(CATEGORY_IMAGES[self.name])
        if self.parent_id:
            return self.parent.static_image()
        return static_url('img/categories/default.svg')

    def image_or_static(self):
        return self.get_image() or self.static_image()


CATEGORY_IMAGES = {
    'Аксессуары': 'img/categories/accessories.svg',
    'Витамины': 'img/categories/vitamins.svg',
    'Здоровье и уход': 'img/categories/vitamins.svg',
    'Игрушки': 'img/categories/toys.svg',
    'Корм для кошек': 'img/categories/cat-food.svg',
    'Корм для собак': 'img/categories/dog-food.svg',
}


class Supplier(models.Model):
    """Поставщик"""
    name = models.CharField(max_length=200, verbose_name='Название')
    address = models.TextField(verbose_name='Адрес')
    phone = models.CharField(max_length=20, validators=[phone_validator], verbose_name='Телефон')
    email = models.EmailField(blank=True, verbose_name='Email')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    class Meta:
        verbose_name = 'Поставщик'
        verbose_name_plural = 'Поставщики'
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    """Товар"""
    article = models.CharField(max_length=50, unique=True, verbose_name='Артикул')
    name = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    price = models.DecimalField(max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0)], verbose_name='Цена')
    stock = models.PositiveIntegerField(default=0, verbose_name='Количество на складе')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True,
                                 related_name='products', verbose_name='Категория')
    suppliers = models.ManyToManyField(Supplier, through='Supply',
                                       related_name='products', verbose_name='Поставщики')
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name='Изображение')
    image_url = models.URLField(blank=True, null=True, verbose_name='URL изображения')
    picture = models.CharField(max_length=200, blank=True, verbose_name='Картинка (путь в static)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['name']

    def __str__(self):
        return f'{self.article} - {self.name}'

    def get_image(self):
        if self.image:
            return self.image.url
        elif self.image_url:
            return self.image_url
        return None

    def image_or_static(self):
        if self.get_image():
            return self.get_image()
        if self.picture:
            return static_url(self.picture)
        if self.category:
            return self.category.static_image()
        return static_url('img/categories/default.svg')


class Supply(models.Model):
    """Поставка (связь товара и поставщика)"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, verbose_name='Поставщик')
    quantity = models.PositiveIntegerField(verbose_name='Количество')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена поставки')
    date = models.DateField(verbose_name='Дата поставки')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    class Meta:
        verbose_name = 'Поставка'
        verbose_name_plural = 'Поставки'
        ordering = ['-date']

    def __str__(self):
        return f'{self.supplier} → {self.product} ({self.date})'


class Client(models.Model):
    """Клиент (постоянный покупатель)"""
    user = models.OneToOneField(User, on_delete=models.CASCADE,
                                related_name='client', verbose_name='Пользователь')
    phone = models.CharField(max_length=20, validators=[phone_validator], verbose_name='Телефон')
    address = models.TextField(blank=True, verbose_name='Адрес')
    birth_date = models.DateField(verbose_name='Дата рождения')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ['user__last_name']

    def __str__(self):
        return f'{self.user.get_full_name()} ({self.phone})'

    def age(self):
        today = timezone.now().date()
        delta = today - self.birth_date
        return delta.days // 365


class Employee(models.Model):
    """Сотрудник"""
    user = models.OneToOneField(User, on_delete=models.CASCADE,
                                related_name='employee', verbose_name='Пользователь')
    phone = models.CharField(max_length=20, validators=[phone_validator], verbose_name='Телефон')
    position = models.CharField(max_length=100, verbose_name='Должность')
    birth_date = models.DateField(verbose_name='Дата рождения')
    hired_at = models.DateField(verbose_name='Дата найма')

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
        ordering = ['user__last_name']

    def __str__(self):
        return f'{self.user.get_full_name()} — {self.position}'

    def age(self):
        today = timezone.now().date()
        delta = today - self.birth_date
        return delta.days // 365


class Sale(models.Model):
    """Продажа"""
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True,
                               blank=True, related_name='sales', verbose_name='Клиент')
    employee = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True,
                                 related_name='sales', verbose_name='Сотрудник')
    date = models.DateTimeField(default=timezone.now, verbose_name='Дата продажи')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    class Meta:
        verbose_name = 'Продажа'
        verbose_name_plural = 'Продажи'
        ordering = ['-date']

    def __str__(self):
        return f'Продажа №{self.pk} от {self.date.strftime("%d/%m/%Y")}'

    def total(self):
        return sum(item.total_price() for item in self.items.all())


class SaleItem(models.Model):
    """Позиция в продаже"""
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE,
                             related_name='items', verbose_name='Продажа')
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='sale_items', verbose_name='Товар')
    quantity = models.PositiveIntegerField(verbose_name='Количество')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена за единицу')

    class Meta:
        verbose_name = 'Позиция продажи'
        verbose_name_plural = 'Позиции продажи'

    def __str__(self):
        return f'{self.product} x {self.quantity}'

    def total_price(self):
        return self.quantity * self.price

# ===================== Контрольная работа: новые сущности =====================

def static_url(path):
    """URL статического файла (работает и с ManifestStaticFilesStorage)."""
    from django.templatetags.static import static
    return static(path) if path else ''


class Article(models.Model):
    """Новость / статья"""
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    summary = models.CharField(max_length=300, verbose_name='Краткое содержание (одно предложение)')
    content = models.TextField(verbose_name='Текст статьи')
    image = models.CharField(max_length=200, blank=True, verbose_name='Картинка (путь в static)')
    published_at = models.DateTimeField(default=timezone.now, verbose_name='Дата публикации')

    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Новости'
        ordering = ['-published_at']

    def __str__(self):
        return self.title

    def image_url(self):
        return static_url(self.image)

    def paragraphs(self):
        return [p.strip() for p in self.content.split('\n') if p.strip()]


class FAQ(models.Model):
    """Словарь терминов и понятий / часто задаваемые вопросы"""
    question = models.CharField(max_length=255, verbose_name='Вопрос / термин')
    answer = models.TextField(verbose_name='Ответ')
    added_at = models.DateField(default=timezone.localdate, verbose_name='Дата добавления')

    class Meta:
        verbose_name = 'Термин / вопрос'
        verbose_name_plural = 'Словарь терминов и понятий'
        ordering = ['-added_at', 'question']

    def __str__(self):
        return self.question


class Contact(models.Model):
    """Контактное лицо (сотрудник на странице «Контакты»)"""
    full_name = models.CharField(max_length=150, verbose_name='ФИО')
    position = models.CharField(max_length=100, verbose_name='Должность')
    duties = models.TextField(verbose_name='Выполняемые работы')
    phone = models.CharField(max_length=20, validators=[phone_validator], verbose_name='Телефон')
    email = models.EmailField(verbose_name='Email')
    photo = models.CharField(max_length=200, blank=True, verbose_name='Фото (путь в static)')
    order = models.PositiveSmallIntegerField(default=0, verbose_name='Порядок')

    class Meta:
        verbose_name = 'Контакт'
        verbose_name_plural = 'Контакты'
        ordering = ['order', 'full_name']

    def __str__(self):
        return f'{self.full_name} — {self.position}'

    def photo_url(self):
        return static_url(self.photo)

    def phone_href(self):
        return 'tel:' + ''.join(c for c in self.phone if c.isdigit() or c == '+')


class Vacancy(models.Model):
    """Вакансия"""
    title = models.CharField(max_length=150, verbose_name='Должность')
    description = models.TextField(verbose_name='Описание')
    requirements = models.TextField(blank=True, verbose_name='Требования')
    salary = models.PositiveIntegerField(null=True, blank=True, verbose_name='Зарплата, руб.')
    schedule = models.CharField(max_length=100, blank=True, verbose_name='График')
    is_open = models.BooleanField(default=True, verbose_name='Открыта')
    created_at = models.DateField(default=timezone.localdate, verbose_name='Дата публикации')

    class Meta:
        verbose_name = 'Вакансия'
        verbose_name_plural = 'Вакансии'
        ordering = ['-is_open', '-created_at']

    def __str__(self):
        return self.title


class Review(models.Model):
    """Отзыв покупателя"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews',
                             verbose_name='Пользователь')
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name='Оценка')
    text = models.TextField(verbose_name='Текст отзыва')
    created_at = models.DateTimeField(default=timezone.now, verbose_name='Дата')

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username}: {self.rating}★'

    def stars(self):
        return '★' * self.rating + '☆' * (5 - self.rating)


class PromoCode(models.Model):
    """Промокод / купон"""
    code = models.CharField(max_length=30, unique=True, verbose_name='Код')
    description = models.CharField(max_length=255, verbose_name='Описание')
    discount = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(90)], verbose_name='Скидка, %')
    valid_from = models.DateField(verbose_name='Действует с')
    valid_until = models.DateField(verbose_name='Действует по')

    class Meta:
        verbose_name = 'Промокод'
        verbose_name_plural = 'Промокоды и купоны'
        ordering = ['-valid_until']

    def __str__(self):
        return self.code

    def is_active(self):
        today = timezone.localdate()
        return self.valid_from <= today <= self.valid_until
    is_active.boolean = True
    is_active.short_description = 'Действует'


class Partner(models.Model):
    """Компания-партнёр"""
    name = models.CharField(max_length=100, verbose_name='Название')
    url = models.URLField(verbose_name='Сайт')
    logo = models.CharField(max_length=200, verbose_name='Логотип (путь в static)')

    class Meta:
        verbose_name = 'Партнёр'
        verbose_name_plural = 'Партнёры'
        ordering = ['name']

    def __str__(self):
        return self.name

    def logo_url(self):
        return static_url(self.logo)
