from rest_framework import serializers

from apps.economic_entities.models import EconomicEntity
from apps.economic_entities.serializers import EconomicEntitySerializer

from django.test import TestCase


class EconomicEntitySerializerTests(TestCase):

    def setUp(self):
        self.parent = EconomicEntity.objects.create(
            name="Parent Company",
            entity_type=EconomicEntity.EntityType.COMPANY,
        )

        self.child = EconomicEntity.objects.create(
            name="Child Factory",
            entity_type=EconomicEntity.EntityType.FACTORY,
            parent=self.parent,
        )

    # Test valid entity serialization.
    def test_serializes_entity_fields(self):
        serializer = EconomicEntitySerializer(self.parent)

        self.assertEqual(
            serializer.data["name"],
            "Parent Company",
        )
        self.assertEqual(
            serializer.data["public_id"],
            str(self.parent.public_id),
        )

    # Test parent identification using public UUID.
    def test_accepts_parent_public_id(self):
        serializer = EconomicEntitySerializer(
            data={
                "name": "New Factory",
                "entity_type": "factory",
                "parent": str(self.parent.public_id),
            }
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(
            serializer.validated_data["parent"],
            self.parent,
        )

    # Test that an entity cannot be its own parent.
    def test_rejects_self_parent(self):
        serializer = EconomicEntitySerializer(
            instance=self.parent,
            data={
                "name": self.parent.name,
                "entity_type": self.parent.entity_type,
                "parent": str(self.parent.public_id),
            },
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("parent", serializer.errors)

    # Test that circular hierarchy relationships are rejected.
    def test_rejects_circular_parent_relationship(self):
        serializer = EconomicEntitySerializer(
            instance=self.parent,
            data={
                "name": self.parent.name,
                "entity_type": self.parent.entity_type,
                "parent": str(self.child.public_id),
            },
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("parent", serializer.errors)

    # Test that read-only fields cannot be changed.
    def test_public_fields_are_read_only(self):
        serializer = EconomicEntitySerializer(
            data={
                "name": "New Company",
                "entity_type": "company",
                "public_id": "00000000-0000-0000-0000-000000000001",
            }
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertNotIn("public_id", serializer.validated_data)

    # Test that invalid entity types are rejected.
    def test_rejects_invalid_entity_type(self):
        serializer = EconomicEntitySerializer(
            data={
                "name": "Invalid Entity",
                "entity_type": "invalid_type",
            }
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("entity_type", serializer.errors)