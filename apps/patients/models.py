from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Patient(models.Model):
    class TreatmentStatus(models.TextChoices):
        ONGOING = "ONGOING", _("Ongoing")
        COMPLETED = "COMPLETED", _("Completed")

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="patient_profile",
    )
    blood_group = models.CharField(max_length=10, blank=True)
    age = models.PositiveSmallIntegerField(null=True, blank=True)
    oral_hygiene_habits = models.TextField(blank=True)
    last_dental_visit_date = models.DateField(null=True, blank=True)
    reason_for_visit = models.TextField(blank=True)
    existing_dental_conditions = models.TextField(blank=True)
    current_medications = models.TextField(blank=True)
    past_dental_treatments = models.TextField(blank=True)
    has_dental_insurance = models.BooleanField(null=True, blank=True)
    dental_insurance_provider = models.CharField(max_length=150, blank=True)
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    treatment_status = models.CharField(
        max_length=20,
        choices=TreatmentStatus.choices,
        default=TreatmentStatus.ONGOING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("id",)
        indexes = [
            models.Index(fields=("treatment_status",), name="patients_status_idx"),
            models.Index(fields=("created_at",), name="patients_created_idx"),
        ]

    def __str__(self) -> str:
        return f"Patient profile for {self.user.email}"
