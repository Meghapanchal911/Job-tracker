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
        entry = self.app.history.first()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.app.history.count(), 1)
