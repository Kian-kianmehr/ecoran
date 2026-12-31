from rest_framework import serializers

from .models import EconomicEntity


class EconomicEntitySerializer(serializers.ModelSerializer):
    parent = serializers.SlugRelatedField(
        slug_field="public_id",
        queryset=EconomicEntity.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = EconomicEntity
        fields = [
            "public_id",
            "name",
            "entity_type",
            "description",
            "parent",
            "operational_status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "public_id",
            "created_at",
            "updated_at",
        ]

    def validate_parent(self, parent):
        if parent is None:
            return parent

        instance = self.instance

        if instance and parent.pk == instance.pk:
            raise serializers.ValidationError(
                "An entity cannot be its own parent."
            )

        ancestor = parent

        while ancestor is not None:
            if instance and ancestor.pk == instance.pk:
                raise serializers.ValidationError(
                    "Circular parent-child relationships are not allowed."
                )

            ancestor = ancestor.parent

        return parent
