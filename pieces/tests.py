from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.groups import MEMBER, STEWARD
from pieces.models import ClayBody, Piece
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


class GalleryTests(TestCase):
    def setUp(self):
        self.member = person('ada', MEMBER)
        self.other = person('bee', MEMBER)
        self.studio = Studio.objects.create(
            name='Riverside kiln room',
            address='12 River Lane',
            description='The gas kiln lives here.',
            created_by=self.member,
        )
        self.clay = ClayBody.objects.create(
            name='Speckled stoneware',
            cone='Cone 6',
            description='A warm body.',
            created_by=self.member,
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

    def test_gallery_lists_published_pieces_only(self):
        response = self.client.get(reverse('gallery'))
        self.assertContains(response, 'Breakfast bowl')
        self.assertNotContains(response, 'Espresso cup')

    def test_search_hides_a_draft_with_the_same_words(self):
        response = self.client.get(reverse('gallery'), {'q': 'espresso'})
        self.assertContains(response, 'Nothing matches.')
        self.assertNotContains(response, 'Espresso cup')

    def test_only_the_owner_opens_a_draft(self):
        url = reverse('piece_detail', kwargs={'slug': self.draft.slug})
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.member)
        self.assertContains(self.client.get(url), 'Espresso cup')

    def test_a_published_piece_is_public(self):
        url = reverse('piece_detail', kwargs={'slug': self.published.slug})
        self.assertContains(self.client.get(url), 'Breakfast bowl')


class PieceWriteTests(TestCase):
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
        self.draft = Piece.objects.create(
            title='Espresso cup',
            owner=self.member,
            studio=self.studio,
            clay=self.clay,
        )

    def test_member_saves_a_draft_in_their_own_name(self):
        self.client.force_login(self.member)
        response = self.client.post(reverse('piece_create'), {
            'title': 'Soup bowl',
            'studio': self.studio.pk,
            'clay': self.clay.pk,
            'notes': 'Wide.',
        })
        piece = Piece.objects.get(title='Soup bowl')
        self.assertRedirects(response, piece.get_absolute_url())
        self.assertEqual(piece.owner, self.member)
        self.assertEqual(piece.status, Piece.Status.DRAFT)
        self.assertNotContains(self.client.get(reverse('gallery')), 'Soup bowl')

    def test_guest_is_sent_to_login(self):
        response = self.client.get(reverse('piece_create'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('piece_create')}")

    def test_steward_cannot_add_a_piece(self):
        self.client.force_login(self.steward)
        response = self.client.get(reverse('piece_create'))
        self.assertEqual(response.status_code, 403)

    def test_another_member_cannot_edit(self):
        self.client.force_login(self.other)
        url = reverse('piece_update', kwargs={'slug': self.draft.slug})
        self.assertEqual(self.client.get(url).status_code, 403)


class ClayTests(TestCase):
    def setUp(self):
        self.member = person('ada', MEMBER)
        self.steward = person('cleo', STEWARD)

    def test_steward_saves_a_clay(self):
        self.client.force_login(self.steward)
        response = self.client.post(reverse('clay_create'), {
            'name': 'Speckled stoneware',
            'cone': 'Cone 6',
            'description': 'A warm body.',
        })
        clay = ClayBody.objects.get(name='Speckled stoneware')
        self.assertRedirects(response, clay.get_absolute_url())
        self.assertEqual(clay.created_by, self.steward)

    def test_member_cannot_add_a_clay(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse('clay_create'))
        self.assertEqual(response.status_code, 403)