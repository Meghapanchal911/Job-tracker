from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Company, Application

User = get_user_model()


class StatusTransitionTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="Pass12345!")
        self.client.force_authenticate(user=self.user)
        self.company = Company.objects.create(user=self.user, name="Acme")
        self.app = Application.objects.create(
            user=self.user, company=self.company, role="Developer"
        )

    def test_cannot_jump_from_wishlist_to_offer(self):
        response = self.client.patch(
            f"/api/applications/{self.app.id}/", {"status": "offer"}, format="json"
        )
        self.assertEqual(response.status_code, 400)

    def test_valid_transition_creates_history(self):
        response = self.client.patch(
            f"/api/applications/{self.app.id}/", {"status": "applied"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.app.history.count(), 1)
class PrivacyTests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username="user1", password="Pass12345!")
        self.user2 = User.objects.create_user(username="user2", password="Pass12345!")
        company = Company.objects.create(user=self.user2, name="Secret Corp")
        self.other_app = Application.objects.create(
            user=self.user2, company=company, role="Hidden Role"
        )
        self.client.force_authenticate(user=self.user1)

    def test_cannot_see_another_users_application(self):
       response = self.client.get(f"/api/applications/{self.other_app.id}/")
       self.assertEqual(response.status_code,404)

    def test_list_does_not_include_other_users_applications(self):
        response = self.client.get("/api/applications/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"], [])