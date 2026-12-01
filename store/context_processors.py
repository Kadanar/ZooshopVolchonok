from django.utils import timezone

from .models import Category


def site(request):
    """Общие данные для всех страниц (бренд, корзина)."""
    cart = request.session.get('cart', {})
    return {
        'BRAND': 'Волчонок',
        'cart_count': sum(cart.values()) if isinstance(cart, dict) else 0,
        'now': timezone.now(),
        # дерево каталога для выпадающего меню
        'nav_categories': Category.objects.filter(parent__isnull=True).prefetch_related('children'),
    }
