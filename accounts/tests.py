from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.groups import MEMBER, STEWARD

User = get_user_model()


def registration(username, email):
    return {
        'username': username,
        'first_name': 'Ada',
        'last_name': 'Clay',
        'email': email,
        'password1': 'StudioKiln48!',
        'password2': 'StudioKiln48!',
    }


class RegisterTests(TestCase):
    def test_new_member_is_logged_in_and_dated(self):
        response = self.client.post(
            reverse('register'),
            registration('ada', 'Ada@Hearth.local'),
        )
        self.assertRedirects(response, reverse('home'))
        user = User.objects.get(username='ada')
        self.assertEqual(user.email, 'ada@hearth.local')
        self.assertEqual(user.membership_started, timezone.localdate())
        self.assertTrue(user.groups.filter(name=MEMBER).exists())
        self.assertTrue(user.has_perm('pieces.add_piece'))
        self.assertTrue(user.has_perm('firings.book_firing'))
        self.assertFalse(user.has_perm('pieces.publish_piece'))
        profile = self.client.get(reverse('profile'))
        self.assertContains(profile, 'Ada Clay')

    def test_same_email_cannot_register_twice(self):
        self.client.post(reverse('register'), registration('ada', 'ada@hearth.local'))
        self.client.logout()
        response = self.client.post(
            reverse('register'),
            registration('bee', 'ADA@hearth.local'),
        )
        self.assertContains(response, 'An account with this email already exists.')
        self.assertFalse(User.objects.filter(username='bee').exists())


class GroupTests(TestCase):
    def test_steward_publishes_and_does_not_add_pieces(self):
        codenames = set(
            Group.objects.get(name=STEWARD).permissions.values_list('codename', flat=True)
        )
        self.assertIn('publish_piece', codenames)
        self.assertIn('add_firing', codenames)
        self.assertIn('add_studio', codenames)
        self.assertNotIn('add_piece', codenames)


class ProfileTests(TestCase):
    def setUp(self):
        self.member = User.objects.create_user(
            username='ada',
            password='StudioKiln48!',
            email='ada@hearth.local',
            first_name='Ada',
            last_name='Clay',
        )
        self.member.groups.add(Group.objects.get(name=MEMBER))
        User.objects.create_user(
            username='bee',
            password='StudioKiln48!',
            email='bee@hearth.local',
            first_name='Bee',
            last_name='Clay',
        )

    def test_guest_is_sent_to_login(self):
        response = self.client.get(reverse('profile'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('profile')}")

    def test_username_stays_and_phone_is_saved(self):
        self.client.force_login(self.member)
        response = self.client.post(reverse('profile_edit'), {
            'username': 'hacker',
            'first_name': 'Ada',
            'last_name': 'Clay',
            'email': 'ada@hearth.local',
            'phone': '+359888123456',
            'bio': 'Bowls.',
            'membership_started': '2000-01-01',
        })
        self.assertRedirects(response, reverse('profile'))
        self.member.refresh_from_db()
        self.assertEqual(self.member.username, 'ada')
        self.assertEqual(self.member.phone, '+359888123456')
        self.assertEqual(self.member.bio, 'Bowls.')
        self.assertIsNone(self.member.membership_started)

    def test_email_already_used_by_someone_else_is_rejected(self):
        self.client.force_login(self.member)
        response = self.client.post(reverse('profile_edit'), {
            'first_name': 'Ada',
            'last_name': 'Clay',
            'email': 'BEE@hearth.local',
            'phone': '',
            'bio': '',
        })
        self.assertContains(response, 'An account with this email already exists.')
        self.member.refresh_from_db()
        self.assertEqual(self.member.email, 'ada@hearth.local')

    def test_logout_is_a_post(self):
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'))
        self.assertRedirects(
            self.client.get(reverse('profile')),
            f"{reverse('login')}?next={reverse('profile')}",
        )