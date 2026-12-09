from rest_framework.routers import DefaultRouter

from . import views


router = DefaultRouter()

router.register(
    r"clients",
    views.ClientViewSet,
    basename="client"
)

router.register(
    r"vehicles",
    views.VehicleViewSet,
    basename="vehicle"
)

router.register(
    r"employees",
    views.EmployeeViewSet,
    basename="employee"
)

router.register(
    r"repair-bays",
    views.RepairBayViewSet,
    basename="repair-bay"
)

router.register(
    r"services",
    views.ServiceViewSet,
    basename="service"
)

router.register(
    r"work-orders",
    views.WorkOrderViewSet,
    basename="work-order"
)

router.register(
    r"work-order-services",
    views.WorkOrderServiceViewSet,
    basename="work-order-service"
)

router.register(
    r"spare-parts",
    views.SparePartViewSet,
    basename="spare-part"
)

router.register(
    r"work-order-parts",
    views.WorkOrderPartViewSet,
    basename="work-order-part"
)

router.register(
    r"stock-movements",
    views.StockMovementViewSet,
    basename="stock-movement"
)

router.register(
    r"purchase-requests",
    views.PurchaseRequestViewSet,
    basename="purchase-request"
)

router.register(
    r"purchase-request-items",
    views.PurchaseRequestItemViewSet,
    basename="purchase-request-item"
)

router.register(
    r"payments",
    views.PaymentViewSet,
    basename="payment"
)


urlpatterns = router.urls