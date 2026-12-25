from django.test import TestCase
from django.urls import reverse
from .models import User, Post
import json

class NetWorkTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

    def test_create_post(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )
        response = self.client.post(reverse("index"), {
            "content": "Hello Network"
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Post.objects.count(), 1)
        self.assertEqual(Post.objects.first().content, "Hello Network")

    def test_guest_cannot_create_post(self):

        response = self.client.post(reverse("index"), {
            "content": "Guest post"
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Post.objects.count(), 0)

    def test_like_post(self):

        post = Post.objects.create(
            user=self.user,
            content="Test post"
        )
        self.client.login(
            username="testuser",
            password="testpassword123"
        )
        response = self.client.post(
            reverse("like_post", 
            args=[post.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(post.likes.count(), 1)
        self.assertIn(self.user, post.likes.all())

    def test_unlike_post(self):
    
        post = Post.objects.create(
            user=self.user,
            content="Test post"
        )
        post.likes.add(self.user)

        self.client.login(
            username="testuser",
            password="testpassword123"
        )
        response = self.client.post(
            reverse("like_post", 
            args=[post.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(self.user, post.likes.all())

    def test_edit_own_post(self):

        post = Post.objects.create(
            user=self.user,
            content="Old content"
        )
        self.client.login(
            username="testuser",
            password="testpassword123"
        )
        response = self.client.put(
            reverse("edit_post", args=[post.id]),
            data='{"content":"New content"}',
            content_type="application/json"
        )
        post.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(post.content, "New content")

    def test_cannot_edit_others_post(self):

        other_user = User.objects.create_user(
            username="otheruser",
            password="otherpassword123"
        )
        post = Post.objects.create(
            user=other_user,
            content="Original content"
        )
        self.client.login(
            username="testuser",
            password="testpassword123"
        )
        response = self.client.put(
            reverse("edit_post", args=[post.id]),
            data=json.dumps({"content": "Hacked content"}),
            content_type="application/json"
        )
        post.refresh_from_db()

        self.assertEqual(response.status_code, 403)
        self.assertEqual(post.content, "Original content")

    def test_follow_user(self):

        other_user = User.objects.create_user(
            username= "otheruser",
            password="otherpassword123"
        )
        self.client.login(
            username="testuser",
            password="testpassword123"
        )
        response = self.client.post(
            reverse("follow", args=["otheruser"])
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(other_user, self.user.following.all())

    def test_unfollow_user(self):

        other_user = User.objects.create_user(
            username= "otheruser",
            password="otherpassword123"
        )
        self.user.following.add(other_user)

        self.client.login(
            username="testuser",
            password="testpassword123"
        )
        response = self.client.post(
            reverse("unfollow", args=["otheruser"])
        )
        self.assertEqual(response.status_code, 302)
        self.assertNotIn(other_user, self.user.following.all())

    def test_guest_cannot_follow(self):

        other_user = User.objects.create_user(
            username = "otheruser", 
            password = "otherapssword123"
        )
        response = self.client.post(
            reverse("follow", args=["otheruser"])
        )
        self.assertEqual(response.status_code, 302)
        self.assertNotIn(other_user, self.user.following.all())

    def test_pagination(self):

        for i in range(11):
            Post.objects.create(
                user=self.user,
                content=f"Post {i}"
            )
        response = self.client.get(reverse("index"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 10)
        self.assertTrue(response.context["page_obj"].has_next())