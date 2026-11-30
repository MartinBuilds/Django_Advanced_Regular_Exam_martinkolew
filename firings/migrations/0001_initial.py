import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('pieces', '0001_initial'),
        ('workshop', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Firing',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('scheduled_for', models.DateTimeField()),
                ('temperature', models.PositiveIntegerField(help_text='Target temperature in °C.')),
                ('status', models.CharField(choices=[('open', 'Open'), ('closed', 'Closed'), ('done', 'Done'), ('cancelled', 'Cancelled')], default='open', max_length=16)),
                ('notes', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('kiln', models.ForeignKey(limit_choices_to={'kind': 'kiln'}, on_delete=django.db.models.deletion.PROTECT, related_name='firings', to='workshop.equipment')),
                ('lead', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='led_firings', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['scheduled_for'],
                'permissions': [('book_firing', 'Can book a piece into a firing')],
            },
        ),
        migrations.CreateModel(
            name='FiringBooking',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('booked_at', models.DateTimeField(auto_now_add=True)),
                ('booked_by', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='bookings', to=settings.AUTH_USER_MODEL)),
                ('firing', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='bookings', to='firings.firing')),
                ('piece', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='bookings', to='pieces.piece')),
            ],
            options={
                'ordering': ['booked_at'],
            },
        ),
        migrations.AddField(
            model_name='firing',
            name='pieces',
            field=models.ManyToManyField(blank=True, related_name='firings', through='firings.FiringBooking', to='pieces.piece'),
        ),
        migrations.AddConstraint(
            model_name='firingbooking',
            constraint=models.UniqueConstraint(fields=('firing', 'piece'), name='one_booking_per_piece_per_firing'),
        ),
        migrations.AddIndex(
            model_name='firing',
            index=models.Index(fields=['status', 'scheduled_for'], name='firings_fir_status_6f9035_idx'),
        ),
    ]