# Remove user fields from models

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0011_alter_businessprofile_defaults'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='externalsystem',
            name='user',
        ),
        migrations.RemoveField(
            model_name='businessprofile',
            name='user',
        ),
    ]
