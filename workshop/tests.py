from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.groups import MEMBER, STEWARD
from workshop.models import Studio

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


class StudioTests(TestCase):
    def setUp(self):
        self.member = person('ada', MEMBER)
        self.steward = person('cleo', STEWARD)

    def test_steward_saves_a_studio(self):
        self.client.force_login(self.steward)
        response = self.client.post(reverse('studio_create'), {
            'name': 'Riverside kiln room',
            'address': '12 River Lane',
            'description': 'The gas kiln lives here.',
        })
        studio = Studio.objects.get(name='Riverside kiln room')
        self.assertRedirects(response, studio.get_absolute_url())
        self.assertEqual(studio.created_by, self.steward)

    def test_member_cannot_add_a_studio(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse('studio_create'))
        self.assertEqual(response.status_code, 403)