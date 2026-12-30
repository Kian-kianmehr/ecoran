import uuid

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.economic_entities.models import EconomicEntity


class EconomicEntityModelTests(TestCase):

    # Tests entity creation and default field values.
    def test_create_entity(self):
        entity = EconomicEntity.objects.create(
            name="Test Factory",
            entity_type=EconomicEntity.EntityType.FACTORY,
        )

        self.assertIsInstance(entity.public_id, uuid.UUID)
        self.assertEqual(
            entity.operational_status,
            EconomicEntity.OperationalStatus.UNKNOWN,
        )
        self.assertEqual(entity.name, "Test Factory")

    # Tests the parent-child relationship.
    def test_parent_child_relationship(self):
        parent = EconomicEntity.objects.create(
            name="Parent Company",
            entity_type=EconomicEntity.EntityType.COMPANY,
        )

        child = EconomicEntity.objects.create(
            name="Child Factory",
            entity_type=EconomicEntity.EntityType.FACTORY,
            parent=parent,
        )

        self.assertEqual(child.parent, parent)
        self.assertIn(child, parent.children.all())

    # Tests support for multi-level entity hierarchies.
    def test_multi_level_hierarchy(self):
        company = EconomicEntity.objects.create(
            name="Company",
            entity_type=EconomicEntity.EntityType.COMPANY,
        )

        factory = EconomicEntity.objects.create(
            name="Factory",
            entity_type=EconomicEntity.EntityType.FACTORY,
            parent=company,
        )

        warehouse = EconomicEntity.objects.create(
            name="Warehouse",
            entity_type=EconomicEntity.EntityType.WAREHOUSE,
            parent=factory,
        )

        self.assertEqual(factory.parent, company)
        self.assertEqual(warehouse.parent, factory)
        self.assertIn(warehouse, company.children.first().children.all())

    # Tests that an entity cannot be its own parent.
    def test_entity_cannot_be_its_own_parent(self):
        entity = EconomicEntity.objects.create(
            name="Test Company",
            entity_type=EconomicEntity.EntityType.COMPANY,
        )

        entity.parent = entity

        with self.assertRaises(ValidationError):
            entity.full_clean()

    # Tests that circular parent-child relationships are rejected.
    def test_circular_hierarchy_is_not_allowed(self):
        company = EconomicEntity.objects.create(
            name="Company",
            entity_type=EconomicEntity.EntityType.COMPANY,
        )

        factory = EconomicEntity.objects.create(
            name="Factory",
            entity_type=EconomicEntity.EntityType.FACTORY,
            parent=company,
        )

        warehouse = EconomicEntity.objects.create(
            name="Warehouse",
            entity_type=EconomicEntity.EntityType.WAREHOUSE,
            parent=factory,
        )

        company.parent = warehouse

        with self.assertRaises(ValidationError):
            company.full_clean()

    # Tests that invalid entity types are rejected.
    def test_invalid_entity_type_is_rejected(self):
        entity = EconomicEntity(
            name="Invalid Entity",
            entity_type="invalid_type",
        )

        with self.assertRaises(ValidationError):
            entity.full_clean()
