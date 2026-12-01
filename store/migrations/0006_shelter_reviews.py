"""Отзывы о приюте «Волчонка»."""
import datetime

from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.utils import timezone

REVIEWS = [
    ('natasha_lis', 'Наталья', 5,
     'Взяли из приюта рыжего кота Персика — ласковый, мурчит как трактор и спит только у нас в ногах. '
     'Волонтёры рассказали про его характер, прививки и привычки. Спасибо, что дали ему второй шанс!',
     datetime.datetime(2026, 11, 29, 15, 10)),
    ('dima_and_bim', 'Дмитрий', 5,
     'Приезжали в приют на день открытых дверей и влюбились в лопоухого щенка Бима. '
     'Все собаки ухоженные, весёлые, вольеры чистые. Теперь Бим живёт с нами и уже выучил команду «сидеть».',
     datetime.datetime(2026, 11, 24, 18, 45)),
    ('yulia_m', 'Юлия', 5,
     'Видели в приюте лисёнка, которого выхаживают после травмы, и ёжика Колючку — невероятно милые! '
     'Приятно знать, что часть денег за корм для моей собаки идёт на них.',
     datetime.datetime(2026, 11, 16, 12, 20)),
]


def add_reviews(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    Review = apps.get_model('store', 'Review')
    tz = timezone.get_default_timezone()
    for username, first_name, rating, text, created in REVIEWS:
        user, _ = User.objects.get_or_create(
            username=username,
            defaults={'first_name': first_name, 'password': make_password(None)})
        if not Review.objects.filter(user=user, text=text).exists():
            Review.objects.create(user=user, rating=rating, text=text,
                                  created_at=timezone.make_aware(created, tz))


class Migration(migrations.Migration):

    dependencies = [
        ('store', '0005_director_name'),
    ]

    operations = [
        migrations.RunPython(add_reviews, migrations.RunPython.noop),
    ]
