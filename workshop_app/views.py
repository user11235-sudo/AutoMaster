from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from decimal import Decimal

from django.db import transaction

from rest_framework.exceptions import ValidationError

from .models import (
    Client,
    Vehicle,
    Employee,
    RepairBay,
    Service,
    WorkOrder,
    WorkOrderService,
    SparePart,
    WorkOrderPart,
    StockMovement,
    PurchaseRequest,
    PurchaseRequestItem,
    Payment,
)

from .serializers import (
    ClientSerializer,
    VehicleSerializer,
    EmployeeSerializer,
    RepairBaySerializer,
    ServiceSerializer,
    WorkOrderSerializer,
    WorkOrderServiceSerializer,
    SparePartSerializer,
    WorkOrderPartSerializer,
    StockMovementSerializer,
    PurchaseRequestSerializer,
    PurchaseRequestItemSerializer,
    PaymentSerializer,
)

class ProtectedModelViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAuthenticated]

class ClientViewSet(ProtectedModelViewSet):

    queryset = Client.objects.all().order_by("full_name")

    serializer_class = ClientSerializer

class VehicleViewSet(ProtectedModelViewSet):

    queryset = Vehicle.objects.select_related("client").all()

    serializer_class = VehicleSerializer
class EmployeeViewSet(ProtectedModelViewSet):

    queryset = Employee.objects.select_related("user").all()

    serializer_class = EmployeeSerializer
class RepairBayViewSet(ProtectedModelViewSet):

    queryset = RepairBay.objects.all()

    serializer_class = RepairBaySerializer
class ServiceViewSet(ProtectedModelViewSet):

    queryset = Service.objects.all()

    serializer_class = ServiceSerializer
class WorkOrderViewSet(ProtectedModelViewSet):

    queryset = WorkOrder.objects.select_related(
        "vehicle",
        "vehicle__client",
        "service_advisor",
        "mechanic",
        "repair_bay"
    ).all()

    serializer_class = WorkOrderSerializer
class WorkOrderServiceViewSet(ProtectedModelViewSet):

    queryset = WorkOrderService.objects.select_related(
        "work_order",
        "service"
    ).all()

    serializer_class = WorkOrderServiceSerializer
class SparePartViewSet(ProtectedModelViewSet):

    queryset = SparePart.objects.all()

    serializer_class = SparePartSerializer
class WorkOrderPartViewSet(ProtectedModelViewSet):

    queryset = WorkOrderPart.objects.select_related(
        "work_order",
        "spare_part"
    ).all()

    serializer_class = WorkOrderPartSerializer
class StockMovementViewSet(viewsets.ModelViewSet):

    queryset = StockMovement.objects.select_related(
        "spare_part",
        "work_order"
    ).all()

    serializer_class = StockMovementSerializer

    permission_classes = [IsAuthenticated]

    http_method_names = ["get", "post", "head", "options"]

    @transaction.atomic
    def perform_create(self, serializer):

        spare_part = SparePart.objects.select_for_update().get(
            pk=serializer.validated_data["spare_part"].pk
        )

        movement_type = serializer.validated_data["movement_type"]

        quantity = serializer.validated_data["quantity"]

        work_order = serializer.validated_data.get("work_order")

        if quantity <= Decimal("0"):
            raise ValidationError({
                "quantity": "Количество должно быть больше нуля."
            })

        # Для операций по заказу необходим заказ-наряд

        if movement_type in [
            StockMovement.MovementType.RESERVATION,
            StockMovement.MovementType.RELEASE,
            StockMovement.MovementType.ISSUE,
        ] and work_order is None:

            raise ValidationError({
                "work_order": "Для этой операции необходимо указать заказ."
            })

        # 1. ПОСТУПЛЕНИЕ

        if movement_type == StockMovement.MovementType.RECEIPT:

            spare_part.stock_quantity += quantity

        # 2. РЕЗЕРВИРОВАНИЕ

        elif movement_type == StockMovement.MovementType.RESERVATION:

            available = (
                spare_part.stock_quantity -
                spare_part.reserved_quantity
            )

            if quantity > available:

                raise ValidationError({
                    "quantity": "Недостаточно свободных запчастей на складе."
                })

            spare_part.reserved_quantity += quantity

        # Определяем действующий резерв конкретного заказа

        elif movement_type in [
            StockMovement.MovementType.RELEASE,
            StockMovement.MovementType.ISSUE,
        ]:

            movements = StockMovement.objects.filter(
                spare_part=spare_part,
                work_order=work_order
            )

            reserved_for_order = sum(
                (
                    movement.quantity
                    if movement.movement_type == StockMovement.MovementType.RESERVATION
                    else -movement.quantity
                    if movement.movement_type in [
                        StockMovement.MovementType.RELEASE,
                        StockMovement.MovementType.ISSUE,
                    ]
                    else Decimal("0")
                )
                for movement in movements
            )

            if quantity > reserved_for_order:

                raise ValidationError({
                    "quantity": "Недостаточно зарезервированных запчастей для этого заказа."
                })

            # 3. СНЯТИЕ РЕЗЕРВА

            if movement_type == StockMovement.MovementType.RELEASE:

                spare_part.reserved_quantity -= quantity

            # 4. ВЫДАЧА В РЕМОНТ

            elif movement_type == StockMovement.MovementType.ISSUE:

                spare_part.stock_quantity -= quantity

                spare_part.reserved_quantity -= quantity

        # 5. СПИСАНИЕ

        elif movement_type == StockMovement.MovementType.WRITE_OFF:

            available = (
                spare_part.stock_quantity -
                spare_part.reserved_quantity
            )

            if quantity > available:

                raise ValidationError({
                    "quantity": "Невозможно списать зарезервированные или отсутствующие запчасти."
                })

            spare_part.stock_quantity -= quantity

        # Сохраняем изменения остатков

        spare_part.save(
            update_fields=[
                "stock_quantity",
                "reserved_quantity",
            ]
        )

        # Регистрируем складскую операцию

        serializer.save(spare_part=spare_part)
class PurchaseRequestViewSet(ProtectedModelViewSet):

    queryset = PurchaseRequest.objects.select_related(
        "created_by"
    ).all()

    serializer_class = PurchaseRequestSerializer
class PurchaseRequestItemViewSet(ProtectedModelViewSet):

    queryset = PurchaseRequestItem.objects.select_related(
        "purchase_request",
        "spare_part"
    ).all()

    serializer_class = PurchaseRequestItemSerializer
class PaymentViewSet(ProtectedModelViewSet):

    queryset = Payment.objects.select_related(
        "work_order"
    ).all()

    serializer_class = PaymentSerializer