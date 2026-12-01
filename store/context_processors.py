from django.utils import timezone


def site(request):
    """Общие данные для всех страниц (бренд, корзина)."""
    cart = request.session.get('cart', {})
    return {
        'BRAND': 'Волчонок',
        'cart_count': sum(cart.values()) if isinstance(cart, dict) else 0,
        'now': timezone.now(),
    }
