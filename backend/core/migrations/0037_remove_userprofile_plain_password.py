# Generated manually for security enhancement
# حذف فیلد plain_password برای امنیت بیشتر

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0036_userprofile_plain_password'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='userprofile',
            name='plain_password',
        ),
    ]

