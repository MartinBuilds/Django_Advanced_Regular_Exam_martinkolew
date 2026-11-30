import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('workshop', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='ClayBody',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('slug', models.SlugField(blank=True, max_length=140, unique=True)),
                ('name', models.CharField(max_length=120, unique=True)),
                ('cone', models.CharField(help_text='For example: cone 6.', max_length=40)),
                ('description', models.TextField()),
                ('created_by', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='clays', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name_plural': 'clay bodies',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Glaze',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('slug', models.SlugField(blank=True, max_length=140, unique=True)),
                ('name', models.CharField(max_length=120, unique=True)),
                ('color', models.CharField(max_length=40)),
                ('finish', models.CharField(choices=[('gloss', 'Gloss'), ('satin', 'Satin'), ('matte', 'Matte')], max_length=16)),
                ('food_safe', models.BooleanField(default=False)),
                ('description', models.TextField()),
                ('created_by', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='glazes', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Piece',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('slug', models.SlugField(blank=True, max_length=140, unique=True)),
                ('title', models.CharField(max_length=140, validators=[django.core.validators.MinLengthValidator(3)])),
                ('notes', models.TextField(blank=True)),
                ('photo', models.ImageField(blank=True, upload_to='pieces/', validators=[django.core.validators.FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])])),
                ('status', models.CharField(choices=[('draft', 'Draft'), ('published', 'Published')], default='draft', max_length=16)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('clay', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='pieces', to='pieces.claybody')),
                ('glazes', models.ManyToManyField(blank=True, related_name='pieces', to='pieces.glaze')),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='pieces', to=settings.AUTH_USER_MODEL)),
                ('studio', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='pieces', to='workshop.studio')),
            ],
            options={
                'ordering': ['-created_at'],
                'permissions': [('publish_piece', 'Can publish a piece in the gallery')],
                'indexes': [models.Index(fields=['status', '-created_at'], name='pieces_piec_status_cd5949_idx')],
            },
        ),
    ]