from rest_framework.routers  import DefaultRouter
from .views import CompanyViewSet, ApplicationViewSet , ContactViewSet

router = DefaultRouter()
router.register("companies",CompanyViewSet, basename= "company")
router.register("applications",ApplicationViewSet,basename="application")
router.register("contacts", ContactViewSet, basename="contact")

urlpatterns = router.urls



