
from django.db.models.deletion import ProtectedError

from rest_framework import viewsets
from rest_framework.exceptions import ValidationError

from .models import EconomicEntity
from .serializers import EconomicEntitySerializer


class EconomicEntityViewSet(viewsets.ModelViewSet):
    lookup_field = "public_id"

    serializer_class = EconomicEntitySerializer

    queryset = EconomicEntity.objects.select_related(
        "parent"
    ).all()

    filterset_fields = [
        "entity_type",
        "operational_status",
        "parent__public_id",
    ]

    search_fields = [
        "name",
        "description",
    ]

    ordering_fields = [
        "name",
        "created_at",
        "updated_at",
    ]

    ordering = ["name"]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({
                "detail": (
                    "This entity cannot be deleted because "
                    "other entities depend on it."
                )
            })