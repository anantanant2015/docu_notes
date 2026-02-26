from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


User = get_user_model()


class UserEmailVerificationTests(TestCase):
	def test_register_creates_inactive_user_and_sends_verification_email(self):
		response = self.client.post(
			reverse("users:register"),
			{
				"username": "newuser",
				"email": "newuser@example.com",
				"password1": "StrongPass123!",
				"password2": "StrongPass123!",
			},
		)

		self.assertRedirects(response, reverse("users:verification_sent"))
		user = User.objects.get(username="newuser")
		self.assertFalse(user.is_active)
		self.assertFalse(user.email_verified)
		self.assertEqual(len(mail.outbox), 1)
		self.assertIn("Verify your DocuNotes account", mail.outbox[0].subject)

	def test_verify_email_activates_user(self):
		user = User.objects.create_user(
			username="inactive",
			email="inactive@example.com",
			password="StrongPass123!",
			is_active=False,
			email_verified=False,
		)
		uid = urlsafe_base64_encode(force_bytes(user.pk))
		token = default_token_generator.make_token(user)

		response = self.client.get(
			reverse("users:verify_email", kwargs={"uidb64": uid, "token": token})
		)

		self.assertRedirects(response, reverse("users:login"))
		user.refresh_from_db()
		self.assertTrue(user.is_active)
		self.assertTrue(user.email_verified)


class UserProfileManagementTests(TestCase):
	def setUp(self):
		self.user = User.objects.create_user(
			username="profileuser",
			email="profile@example.com",
			password="StrongPass123!",
		)

	def test_profile_requires_authentication(self):
		response = self.client.get(reverse("users:profile"))
		self.assertEqual(response.status_code, 302)
		self.assertIn(reverse("users:login"), response.url)

	def test_profile_updates_user_information(self):
		self.client.login(username="profileuser", password="StrongPass123!")
		response = self.client.post(
			reverse("users:profile"),
			{
				"first_name": "Jane",
				"last_name": "Doe",
				"email": "jane@example.com",
				"bio": "Learning Django.",
			},
		)

		self.assertRedirects(response, reverse("users:profile"))
		self.user.refresh_from_db()
		self.assertEqual(self.user.first_name, "Jane")
		self.assertEqual(self.user.last_name, "Doe")
		self.assertEqual(self.user.email, "jane@example.com")
		self.assertEqual(self.user.bio, "Learning Django.")
