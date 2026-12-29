import uuid

from django.core.exceptions import ValidationError
from django.db import models


class EconomicEntity(models.Model):

    class EntityType(models.TextChoices):
        COMPANY = "company", "Company"
        FACTORY = "factory", "Factory"
        MINE = "mine", "Mine"
        FARM = "farm", "Farm"
        INDUSTRIAL_PARK = "industrial_park", "Industrial Park"
        SERVICE_CENTER = "service_center", "Service Center"
        OFFICE = "office", "Office"
        WAREHOUSE = "warehouse", "Warehouse"
        OTHER = "other", "Other"

    class OperationalStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        TEMPORARILY_CLOSED = "temporarily_closed", "Temporarily Closed"
        PERMANENTLY_CLOSED = "permanently_closed", "Permanently Closed"
        UNDER_CONSTRUCTION = "under_construction", "Under Construction"
        PLANNED = "planned", "Planned"
        UNKNOWN = "unknown", "Unknown"

    public_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    name = models.CharField(
        max_length=255,
    )

    entity_type = models.CharField(
        max_length=32,
        choices=EntityType.choices,
    )

    description = models.TextField(
        blank=True,
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="children",
    )

    operational_status = models.CharField(
        max_length=32,
        choices=OperationalStatus.choices,
        default=OperationalStatus.UNKNOWN,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "Economic Entity"
        verbose_name_plural = "Economic Entities"
        ordering = ["name"]

    def clean(self):
        super().clean()

        if self.parent_id is None:
            return

        if self.pk and self.parent_id == self.pk:
            raise ValidationError({
                "parent": "An entity cannot be its own parent."
            })

        ancestor = self.parent

        while ancestor is not None:
            if self.pk and ancestor.pk == self.pk:
                raise ValidationError({
                    "parent": "Circular parent-child relationships are not allowed."
                })

            ancestor = ancestor.parent

    def __str__(self):
        return f"{self.name} ({self.entity_type})"
