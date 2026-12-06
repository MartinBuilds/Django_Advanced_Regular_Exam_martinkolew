from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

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


class ApiTests(TestCase):
    def setUp(self):
        self.client = APIClient(HTTP_HOST='localhost')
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

    def test_published_pieces_are_readable(self):
        listing = self.client.get(reverse('api_piece_list'))
        titles = [row['title'] for row in listing.json()]
        self.assertEqual(listing.status_code, 200)
        self.assertIn('Breakfast bowl', titles)
        self.assertNotIn('Espresso cup', titles)
        detail = self.client.get(reverse('api_piece_detail', kwargs={'pk': self.published.pk}))
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()['clay'], 'Speckled stoneware')
        self.assertTrue(detail.json()['url'].endswith(self.published.get_absolute_url()))

    def test_a_draft_is_missing_and_the_list_refuses_writes(self):
        missing = self.client.get(reverse('api_piece_detail', kwargs={'pk': self.draft.pk}))
        self.assertEqual(missing.status_code, 404)
        refused = self.client.post(reverse('api_piece_list'), {}, format='json')
        self.assertEqual(refused.status_code, 405)

    def test_a_guest_does_not_see_a_draft_on_the_schedule(self):
        response = self.client.get(reverse('api_firing_detail', kwargs={'pk': self.firing.pk}))
        titles = [row['title'] for row in response.json()['bookings']]
        self.assertEqual(response.status_code, 200)
        self.assertIn('Breakfast bowl', titles)
        self.assertIn('Private piece', titles)
        self.assertNotIn('Espresso cup', titles)

    def test_a_member_books_their_own_draft(self):
        fresh = Piece.objects.create(
            title='Soup bowl',
            owner=self.member,
            studio=self.studio,
            clay=self.clay,
        )
        self.client.force_login(self.member)
        response = self.client.post(
            reverse('api_booking_create', kwargs={'pk': self.firing.pk}),
            {'piece': fresh.pk, 'booked_by': self.other.pk},
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        booking = FiringBooking.objects.get(piece=fresh)
        self.assertEqual(booking.booked_by, self.member)
        self.assertEqual(booking.firing, self.firing)
        fresh.refresh_from_db()
        self.assertEqual(fresh.status, Piece.Status.DRAFT)

    def test_the_api_refuses_the_wrong_person(self):
        refused = self.client.post(
            reverse('api_booking_create', kwargs={'pk': self.firing.pk}),
            {'piece': self.draft.pk},
            format='json',
        )
        self.assertEqual(refused.status_code, 403)
        self.client.force_login(self.member)
        stolen = self.client.post(
            reverse('api_booking_create', kwargs={'pk': self.firing.pk}),
            {'piece': self.foreign.pk},
            format='json',
        )
        self.assertEqual(stolen.status_code, 400)
        self.assertFalse(FiringBooking.objects.filter(piece=self.foreign).exists())