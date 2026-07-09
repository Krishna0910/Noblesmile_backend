from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class UserModelTests(APITestCase):
    def test_create_user_hashes_password_and_defaults_to_patient_role(self):
        user = User.objects.create_user(
            email="patient@example.com",
            password="StrongPass123!",
            first_name="Noble",
        )

        self.assertEqual(user.email, "patient@example.com")
        self.assertEqual(user.role, User.Role.PATIENT)
        self.assertTrue(user.check_password("StrongPass123!"))
        self.assertNotEqual(user.password, "StrongPass123!")


class UserApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="AdminPass123!",
        )
        self.patient = User.objects.create_user(
            email="patient@example.com",
            password="PatientPass123!",
            first_name="Patient",
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_jwt_login_returns_tokens_and_user_payload(self):
        url = reverse("token_obtain_pair")
        response = self.client.post(
            url,
            {
                "email": "patient@example.com",
                "password": "PatientPass123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["email"], "patient@example.com")

    def test_admin_can_create_user(self):
        self.authenticate(self.admin)
        response = self.client.post(
            "/api/v1/users/",
            {
                "email": "doctor@example.com",
                "password": "DoctorPass123!",
                "first_name": "Doctor",
                "role": User.Role.DOCTOR,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created = User.objects.get(email="doctor@example.com")
        self.assertEqual(created.role, User.Role.DOCTOR)
        self.assertTrue(created.check_password("DoctorPass123!"))

    def test_non_staff_user_only_sees_self(self):
        self.authenticate(self.patient)
        response = self.client.get("/api/v1/users/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["email"], "patient@example.com")

    def test_user_can_change_own_password(self):
        self.authenticate(self.patient)
        response = self.client.post(
            "/api/v1/users/change-password/",
            {
                "current_password": "PatientPass123!",
                "new_password": "NewPatientPass123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.patient.refresh_from_db()
        self.assertTrue(self.patient.check_password("NewPatientPass123!"))
