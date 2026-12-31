from rest_framework.routers import DefaultRouter

from .views import EconomicEntityViewSet

router = DefaultRouter()

router.register(
    "economic-entities",
    EconomicEntityViewSet,
    basename="economic-entity",
)

urlpatterns = router.urls