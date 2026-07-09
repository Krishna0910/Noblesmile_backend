from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Patient
from .permissions import IsAdminDoctorOrPatientOwner
from .serializers import PatientSerializer, PatientStatusSerializer
from .services import PatientService


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.select_related("user")
    serializer_class = PatientSerializer
    permission_classes = (IsAdminDoctorOrPatientOwner,)
    filterset_fields = ("treatment_status", "blood_group", "has_dental_insurance")
    search_fields = (
        "user__first_name",
        "user__last_name",
        "user__email",
        "user__phone",
        "reason_for_visit",
        "existing_dental_conditions",
    )
    ordering_fields = ("id", "age", "created_at", "updated_at", "last_dental_visit_date")
    ordering = ("id",)

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        if user.is_staff or user.role in {"ADMIN", "DOCTOR"}:
            return queryset

        return queryset.filter(user=user)

    def perform_create(self, serializer):
        patient = PatientService.create_patient(serializer.validated_data.copy())
        serializer.instance = patient

    def perform_update(self, serializer):
        patient = PatientService.update_patient(serializer.instance, serializer.validated_data.copy())
        serializer.instance = patient

    @action(detail=True, methods=("patch",), url_path="status")
    def update_status(self, request, pk=None):
        patient = self.get_object()
        serializer = PatientStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        patient = PatientService.update_treatment_status(patient, serializer.validated_data["status"])
        return Response(PatientSerializer(patient, context=self.get_serializer_context()).data, status=status.HTTP_200_OK)
