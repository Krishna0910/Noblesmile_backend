from __future__ import annotations

from django.utils import timezone
from rest_framework import serializers

from apps.users.serializers import UserSerializer

from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    user_details = UserSerializer(source="user", read_only=True)

    class Meta:
        model = Patient
        fields = (
            "id",
            "user",
            "user_details",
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
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "user_details", "created_at", "updated_at")

    def validate_age(self, value: int | None) -> int | None:
        if value is not None and value > 130:
            raise serializers.ValidationError("Age must be realistic.")
        return value

    def validate_last_dental_visit_date(self, value):
        if value and value > timezone.localdate():
            raise serializers.ValidationError("Last dental visit date cannot be in the future.")
        return value

    def validate(self, attrs):
        has_insurance = attrs.get("has_dental_insurance")
        provider = attrs.get("dental_insurance_provider", "")

        if self.instance and has_insurance is None:
            has_insurance = self.instance.has_dental_insurance

        if has_insurance is True and not provider and not getattr(self.instance, "dental_insurance_provider", ""):
            raise serializers.ValidationError(
                {"dental_insurance_provider": "Insurance provider is required when dental insurance is enabled."}
            )

        return attrs


class PatientStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Patient.TreatmentStatus.choices)
