from django.contrib import admin

from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "age",
        "blood_group",
        "treatment_status",
        "has_dental_insurance",
        "created_at",
    )
    list_filter = ("treatment_status", "blood_group", "has_dental_insurance")
    search_fields = (
        "user__email",
        "user__first_name",
        "user__last_name",
        "user__phone",
        "emergency_contact_phone",
    )
    autocomplete_fields = ("user",)
    readonly_fields = ("created_at", "updated_at")
