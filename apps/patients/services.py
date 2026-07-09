from __future__ import annotations

from typing import Any

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework.exceptions import ValidationError

from .models import Patient

User = get_user_model()


class PatientService:
    writable_fields = {
        "user",
        "blood_group",
        "age",
        "oral_hygiene_habits",
        "last_dental_visit_date",
        "reason_for_visit",
        "existing_dental_conditions",
        "current_medications",
        "past_dental_treatments",
        "has_dental_insurance",
        "dental_insurance_provider",
        "emergency_contact_name",
        "emergency_contact_phone",
        "treatment_status",
    }

    @staticmethod
    def validate_patient_user(user: User) -> None:
        if user.role != User.Role.PATIENT:
            raise ValidationError({"user": "Patient profiles can only be linked to PATIENT users."})

    @classmethod
    @transaction.atomic
    def create_patient(cls, data: dict[str, Any]) -> Patient:
        user = data["user"]
        cls.validate_patient_user(user)
        return Patient.objects.create(**data)

    @classmethod
    @transaction.atomic
    def update_patient(cls, patient: Patient, data: dict[str, Any]) -> Patient:
        user = data.get("user")
        if user is not None:
            cls.validate_patient_user(user)

        for field, value in data.items():
            if field in cls.writable_fields:
                setattr(patient, field, value)

        patient.save()
        return patient

    @classmethod
    @transaction.atomic
    def update_treatment_status(cls, patient: Patient, status: str) -> Patient:
        patient.treatment_status = status
        patient.save(update_fields=("treatment_status", "updated_at"))
        return patient
