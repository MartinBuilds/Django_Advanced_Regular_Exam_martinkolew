from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.groups import MEMBER, STEWARD
from firings.models import Firing, FiringBooking
from pieces.models import ClayBody, Piece
from workshop.models import Equipment, Studio

User = get_user_model()


def person(username, group):
    user = User.objects.create_user(
        username=username,
        password='StudioKiln48!',
        email=f'{username}@hearth.local',
        first_name=username,
        last_name='Clay',
    )
    user.groups.add(Group.objects.get(name=group))
    return user


def local_stamp(when):
    return timezone.localtime(when).strftime('%Y-%m-%dT%H:%M')


class ScheduleTests(TestCase):
    def setUp(self):
        self.member = person('ada', MEMBER)
        self.steward = person('cleo', STEWARD)
        self.studio = Studio.objects.create(
            name='Riverside kiln room',
            address='12 River Lane',
            description='The gas kiln lives here.',
            created_by=self.steward,
        )
        self.kiln = Equipment.objects.create(
            studio=self.studio,
            added_by=self.steward,
            name='Gas kiln',
            kind=Equipment.Kind.KILN,
            max_temperature=1280,
        )

    def test_steward_schedules_an_open_firing(self):
        self.client.force_login(self.steward)
        response = self.client.post(reverse('firing_create'), {
            'kiln': self.kiln.pk,
            'scheduled_for': local_stamp(timezone.now() + timedelta(days=3)),
            'temperature': 1240,
            'status': Firing.Status.OPEN,
            'notes': 'Cone 6.',
        })
        firing = Firing.objects.get()
        self.assertRedirects(response, firing.get_absolute_url())
        self.assertEqual(firing.lead, self.steward)
        self.assertEqual(firing.temperature, 1240)

    def test_an_open_firing_has_to_be_in_the_future(self):
        self.client.force_login(self.steward)
        response = self.client.post(reverse('firing_create'), {
            'kiln': self.kiln.pk,
            'scheduled_for': local_stamp(timezone.now() - timedelta(days=1)),
            'temperature': 1240,
            'status': Firing.Status.OPEN,
            'notes': '',
        })
        self.assertContains(response, 'An open firing has to be in the future.')
        self.assertFalse(Firing.objects.exists())

    def test_temperature_cannot_pass_the_kiln(self):
        self.client.force_login(self.steward)
        response = self.client.post(reverse('firing_create'), {
            'kiln': self.kiln.pk,
            'scheduled_for': local_stamp(timezone.now() + timedelta(days=3)),
            'temperature': 1300,
            'status': Firing.Status.OPEN,
            'notes': '',
        })
        self.assertContains(response, 'This kiln stops at 1280 °C.')
        self.assertFalse(Firing.objects.exists())

    def test_member_cannot_schedule_a_firing(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse('firing_create'))
        self.assertEqual(response.status_code, 403)


class BookingTests(TestCase):
    def setUp(self):
        self.member = person('ada', MEMBER)
        self.other = person('bee', MEMBER)
        self.steward = person('cleo', STEWARD)
        self.studio = Studio.objects.create(
            name='Riverside kiln room',
            address='12 River Lane',
            description='The gas kiln lives here.',
            created_by=self.steward,
        )
        self.clay = ClayBody.objects.create(
            name='Speckled stoneware',
            cone='Cone 6',
            description='A warm body.',
            created_by=self.steward,
        )
        self.kiln = Equipment.objects.create(
            studio=self.studio,
            added_by=self.steward,
            name='Gas kiln',
            kind=Equipment.Kind.KILN,
            max_temperature=1280,
        )
        self.published = Piece.objects.create(
            title='Breakfast bowl',
            owner=self.member,
            studio=self.studio,
            clay=self.clay,
            status=Piece.Status.PUBLISHED,
        )
        self.draft = Piece.objects.create(
            title='Espresso cup',
            owner=self.member,
            studio=self.studio,
            clay=self.clay,
        )
        self.foreign = Piece.objects.create(
            title='Zebra jar',
            owner=self.other,
            studio=self.studio,
            clay=self.clay,
        )
        self.firing = Firing.objects.create(
            kiln=self.kiln,
            lead=self.steward,
            scheduled_for=timezone.now() + timedelta(days=3),
            temperature=1240,
        )

    def test_member_books_their_own_piece(self):
        self.client.force_login(self.member)
        response = self.client.post(
            reverse('booking_create', kwargs={'pk': self.firing.pk}),
            {'piece': self.draft.pk},
        )
        booking = FiringBooking.objects.get()
        self.assertRedirects(response, self.firing.get_absolute_url())
        self.assertEqual(booking.piece, self.draft)
        self.assertEqual(booking.booked_by, self.member)
        self.assertEqual(booking.firing, self.firing)

    def test_member_cannot_book_someone_elses_piece(self):
        self.client.force_login(self.member)
        response = self.client.post(
            reverse('booking_create', kwargs={'pk': self.firing.pk}),
            {'piece': self.foreign.pk},
        )
        self.assertContains(response, 'Select a valid choice.')
        self.assertFalse(FiringBooking.objects.exists())

    def test_a_closed_firing_rejects_a_booking(self):
        self.firing.status = Firing.Status.CLOSED
        self.firing.save()
        self.client.force_login(self.member)
        response = self.client.post(
            reverse('booking_create', kwargs={'pk': self.firing.pk}),
            {'piece': self.draft.pk},
        )
        self.assertContains(response, 'This firing is not open for booking.')
        self.assertFalse(FiringBooking.objects.exists())

    def test_the_schedule_hides_a_draft_title(self):
        FiringBooking.objects.create(
            firing=self.firing,
            piece=self.published,
            booked_by=self.member,
        )
        FiringBooking.objects.create(
            firing=self.firing,
            piece=self.draft,
            booked_by=self.member,
        )
        response = self.client.get(self.firing.get_absolute_url())
        self.assertContains(response, 'Breakfast bowl')
        self.assertContains(response, 'Private piece')
        self.assertNotContains(response, 'Espresso cup')