from django.db import migrations


def rename_director(apps, schema_editor):
    Contact = apps.get_model('store', 'Contact')
    Contact.objects.filter(full_name='Волков Алексей Сергеевич').update(
        full_name='Чумаченко Анна Андреевна')


class Migration(migrations.Migration):

    dependencies = [
        ('store', '0004_seed_content'),
    ]

    operations = [
        migrations.RunPython(rename_director, migrations.RunPython.noop),
    ]
