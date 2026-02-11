# Generated migration for BusinessProfile defaults

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0010_businessprofile_user'),
    ]

    operations = [
        migrations.AlterField(
            model_name='businessprofile',
            name='name',
            field=models.CharField(default='My Business', max_length=255),
        ),
        migrations.AlterField(
            model_name='businessprofile',
            name='mobile',
            field=models.CharField(default='', max_length=20),
        ),
        migrations.AlterField(
            model_name='businessprofile',
            name='location',
            field=models.CharField(default='', max_length=255),
        ),
    ]
