from rest_framework import serializers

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
class ClientSerializer(serializers.ModelSerializer):

    class Meta:
        model = Client
        fields = "__all__"
        read_only_fields = ["id", "created_at"]
class VehicleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Vehicle
        fields = "__all__"
        read_only_fields = ["id", "created_at"]

class EmployeeSerializer(serializers.ModelSerializer):

    class Meta:
        model = Employee
        fields = "__all__"
        read_only_fields = ["id"]
class RepairBaySerializer(serializers.ModelSerializer):

    class Meta:
        model = RepairBay
        fields = "__all__"
        read_only_fields = ["id"]
class ServiceSerializer(serializers.ModelSerializer):

    calculated_cost = serializers.ReadOnlyField()

    class Meta:
        model = Service
        fields = "__all__"
        read_only_fields = ["id"]
class WorkOrderSerializer(serializers.ModelSerializer):

    class Meta:
        model = WorkOrder
        fields = "__all__"
        read_only_fields = ["id", "created_at"]
class WorkOrderServiceSerializer(serializers.ModelSerializer):

    line_total = serializers.ReadOnlyField()

    class Meta:
        model = WorkOrderService
        fields = "__all__"
        read_only_fields = [
            "id",
            "norm_hours_snapshot",
            "hourly_rate_snapshot",
        ]
class SparePartSerializer(serializers.ModelSerializer):

    available_quantity = serializers.ReadOnlyField()

    class Meta:
        model = SparePart
        fields = "__all__"
        read_only_fields = ["id", "available_quantity"]
class WorkOrderSerializer(serializers.ModelSerializer):

    services_total = serializers.ReadOnlyField()

    parts_total = serializers.ReadOnlyField()

    subtotal = serializers.ReadOnlyField()

    discount_amount = serializers.ReadOnlyField()

    total_cost = serializers.ReadOnlyField()

    class Meta:
        model = WorkOrder
        fields = "__all__"
        read_only_fields = [
            "id",
            "created_at",
            "services_total",
            "parts_total",
            "subtotal",
            "discount_amount",
            "total_cost",
        ]
class StockMovementSerializer(serializers.ModelSerializer):

    class Meta:
        model = StockMovement
        fields = "__all__"
        read_only_fields = ["id", "created_at"]
class PurchaseRequestSerializer(serializers.ModelSerializer):

    class Meta:
        model = PurchaseRequest
        fields = "__all__"
        read_only_fields = ["id", "created_at"]
class PurchaseRequestItemSerializer(serializers.ModelSerializer):

    line_total = serializers.ReadOnlyField()

    class Meta:
        model = PurchaseRequestItem
        fields = "__all__"
        read_only_fields = ["id"]
class PaymentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Payment
        fields = "__all__"
        read_only_fields = ["id", "created_at"]
class WorkOrderPartSerializer(serializers.ModelSerializer):

    line_total = serializers.ReadOnlyField()

    class Meta:
        model = WorkOrderPart
        fields = "__all__"
        read_only_fields = [
            "id",
            "unit_price_snapshot",
            "line_total",
        ]