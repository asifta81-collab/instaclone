from django.test import TestCase
from django.urls import reverse
from .models import Post, User


class DeletePostTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create(
            username='owner',
            password='password',
            fullname='Post Owner',
        )
        self.other_user = User.objects.create(
            username='other',
            password='password',
            fullname='Other User',
        )
        self.post = Post.objects.create(
            post_user=self.owner,
            post_file='posts/test.jpg',
        )
        session = self.client.session
        session['user_id'] = self.owner.id
        session.save()

    def test_profile_shows_delete_button_for_post(self):
        response = self.client.get(reverse('profile'))

        self.assertContains(response, 'Delete')
        self.assertContains(
            response,
            reverse('delete_post', args=[self.post.post_id]),
        )

    def test_owner_can_delete_post_from_profile(self):
        response = self.client.post(reverse('delete_post', args=[self.post.post_id]))

        self.assertRedirects(response, reverse('profile'))
        self.assertFalse(Post.objects.filter(post_id=self.post.post_id).exists())

    def test_user_cannot_delete_another_users_post(self):
        session = self.client.session
        session['user_id'] = self.other_user.id
        session.save()

        response = self.client.post(reverse('delete_post', args=[self.post.post_id]))

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Post.objects.filter(post_id=self.post.post_id).exists())

    def test_delete_requires_post_request(self):
        response = self.client.get(reverse('delete_post', args=[self.post.post_id]))

        self.assertEqual(response.status_code, 405)
        self.assertTrue(Post.objects.filter(post_id=self.post.post_id).exists())
