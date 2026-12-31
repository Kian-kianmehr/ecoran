from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from apps.economic_entities.models import EconomicEntity


User = get_user_model()


class EconomicEntityAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="api_test_user",
            password="test-password-123",
        )

        self.client.force_authenticate(user=self.user)

        self.parent = EconomicEntity.objects.create(
            name="Parent Company",
            entity_type=EconomicEntity.EntityType.COMPANY,
        )

        self.child = EconomicEntity.objects.create(
            name="Child Factory",
            entity_type=EconomicEntity.EntityType.FACTORY,
            parent=self.parent,
        )

        self.list_url = reverse("economic-entity-list")

    # Test retrieving the entity list.
    def test_list_entities(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    # Test retrieving an individual entity.
    def test_retrieve_entity(self):
        url = reverse(
            "economic-entity-detail",
            kwargs={"public_id": self.parent.public_id},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Parent Company")

    # Test creating an entity.
    def test_create_entity(self):
        response = self.client.post(
            self.list_url,
            {
                "name": "New Factory",
                "entity_type": "factory",
                "description": "New manufacturing facility",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertTrue(
            EconomicEntity.objects.filter(
                name="New Factory"
            ).exists()
        )

    # Test creating an entity with a parent.
    def test_create_entity_with_parent(self):
        response = self.client.post(
            self.list_url,
            {
                "name": "Another Factory",
                "entity_type": "factory",
                "parent": str(self.parent.public_id),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            response.data["parent"],
            self.parent.public_id,
        )

    # Test updating an entity.
    def test_update_entity(self):
        url = reverse(
            "economic-entity-detail",
            kwargs={"public_id": self.parent.public_id},
        )

        response = self.client.patch(
            url,
            {"name": "Updated Company"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.parent.refresh_from_db()

        self.assertEqual(self.parent.name, "Updated Company")

    # Test deleting an entity without children.
    def test_delete_entity_without_children(self):
        entity = EconomicEntity.objects.create(
            name="Temporary Company",
            entity_type=EconomicEntity.EntityType.COMPANY,
        )

        url = reverse(
            "economic-entity-detail",
            kwargs={"public_id": entity.public_id},
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.assertFalse(
            EconomicEntity.objects.filter(pk=entity.pk).exists()
        )

    # Test preventing deletion of an entity with children.
    def test_cannot_delete_entity_with_children(self):
        url = reverse(
            "economic-entity-detail",
            kwargs={"public_id": self.parent.public_id},
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertTrue(
            EconomicEntity.objects.filter(pk=self.parent.pk).exists()
        )

    # Test filtering entities by type.
    def test_filter_entities_by_type(self):
        response = self.client.get(
            self.list_url,
            {"entity_type": "factory"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["entity_type"],
            "factory",
        )

    # Test searching entities by name.
    def test_search_entities(self):
        response = self.client.get(
            self.list_url,
            {"search": "Child Factory"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    # Test ordering entities by name.
    def test_ordering_entities(self):
        response = self.client.get(
            self.list_url,
            {"ordering": "-name"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        names = [
            entity["name"]
            for entity in response.data["results"]
        ]

        self.assertEqual(
            names,
            sorted(names, reverse=True),
        )

    # Test that anonymous users can read entities.
    def test_anonymous_users_can_list_entities(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # Test that anonymous users cannot create entities.
    def test_anonymous_users_cannot_create_entities(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            self.list_url,
            {
                "name": "Unauthorized Company",
                "entity_type": "company",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )