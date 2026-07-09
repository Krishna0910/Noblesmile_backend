from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Patient

User = get_user_model()


class PatientApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="AdminPass123!",
        )
        self.doctor = User.objects.create_user(
            email="doctor@example.com",
            password="DoctorPass123!",
            role=User.Role.DOCTOR,
        )
        self.patient_user = User.objects.create_user(
            email="patient@example.com",
            password="PatientPass123!",
            role=User.Role.PATIENT,
            first_name="Patient",
        )
        self.other_patient_user = User.objects.create_user(
            email="other@example.com",
            password="OtherPass123!",
            role=User.Role.PATIENT,
        )
        self.patient = Patient.objects.create(
            user=self.patient_user,
            age=32,
            blood_group="O+",
            reason_for_visit="Routine cleaning",
        )
        self.other_patient = Patient.objects.create(user=self.other_patient_user, age=28)

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_admin_can_create_patient_profile_for_patient_user(self):
        self.authenticate(self.admin)
        new_user = User.objects.create_user(
            email="newpatient@example.com",
            password="NewPatient123!",
            role=User.Role.PATIENT,
        )

        response = self.client.post(
            "/api/v1/patients/",
            {
                "user": new_user.id,
                "age": 41,
                "blood_group": "A+",
                "has_dental_insurance": True,
                "dental_insurance_provider": "Noble Care",
                "emergency_contact_name": "Asha",
                "emergency_contact_phone": "9999999999",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Patient.objects.filter(user=new_user).exists())
        self.assertEqual(response.data["treatment_status"], Patient.TreatmentStatus.ONGOING)

    def test_rejects_profile_for_non_patient_user(self):
        self.authenticate(self.admin)

        response = self.client.post(
            "/api/v1/patients/",
            {
                "user": self.doctor.id,
                "age": 35,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("user", response.data["errors"])

    def test_patient_user_only_lists_own_profile(self):
        self.authenticate(self.patient_user)

        response = self.client.get("/api/v1/patients/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], self.patient.id)

    def test_doctor_can_update_treatment_status(self):
        self.authenticate(self.doctor)

        response = self.client.patch(
            f"/api/v1/patients/{self.patient.id}/status/",
            {"status": Patient.TreatmentStatus.COMPLETED},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.patient.refresh_from_db()
        self.assertEqual(self.patient.treatment_status, Patient.TreatmentStatus.COMPLETED)

    def test_rejects_future_last_dental_visit_date(self):
        self.authenticate(self.admin)

        response = self.client.patch(
            f"/api/v1/patients/{self.patient.id}/",
            {"last_dental_visit_date": timezone.localdate() + timedelta(days=1)},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("last_dental_visit_date", response.data["errors"])

    def test_requires_provider_when_insurance_enabled(self):
        self.authenticate(self.admin)

        response = self.client.patch(
            f"/api/v1/patients/{self.patient.id}/",
            {"has_dental_insurance": True},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("dental_insurance_provider", response.data["errors"])
