from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from .models import (
    Client,
    Vehicle,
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


class WorkOrderCalculationTests(TestCase):
    """Проверки расчётов и сохранения ценовых снимков."""

    def setUp(self):
        self.client_obj = Client.objects.create(
            full_name="Тестовый клиент",
            phone="+79990000001",
        )
        self.vehicle = Vehicle.objects.create(
            client=self.client_obj,
            registration_number="ТST-001",
            vin="TESTVIN0000000001",
            brand="Test",
            model="Model",
        )
        self.work_order = WorkOrder.objects.create(
            number="WO-TEST-001",
            vehicle=self.vehicle,
            discount_percent=Decimal("10.00"),
        )
        self.service = Service.objects.create(
            name="Тестовая услуга",
            norm_hours=Decimal("1.50"),
            hourly_rate=Decimal("1000.00"),
        )
        self.spare_part = SparePart.objects.create(
            article="TEST-PART-001",
            name="Тестовая запчасть",
            unit=SparePart.Unit.PIECE,
            purchase_price=Decimal("200.00"),
            selling_price=Decimal("400.00"),
            stock_quantity=Decimal("10.000"),
            reserved_quantity=Decimal("3.000"),
        )

    def test_service_calculated_cost(self):
        self.assertEqual(self.service.calculated_cost, Decimal("1500.0000"))

    def test_work_order_totals_and_discount(self):
        WorkOrderService.objects.create(
            work_order=self.work_order,
            service=self.service,
            quantity=2,
        )
        WorkOrderPart.objects.create(
            work_order=self.work_order,
            spare_part=self.spare_part,
            quantity=Decimal("3.000"),
        )

        self.assertEqual(self.work_order.services_total, Decimal("3000.00"))
        self.assertEqual(self.work_order.parts_total, Decimal("1200.00"))
        self.assertEqual(self.work_order.subtotal, Decimal("4200.00"))
        self.assertEqual(self.work_order.discount_amount, Decimal("420.00"))
        self.assertEqual(self.work_order.total_cost, Decimal("3780.00"))

    def test_work_order_service_keeps_price_snapshot(self):
        item = WorkOrderService.objects.create(
            work_order=self.work_order,
            service=self.service,
            quantity=2,
        )
        self.assertEqual(item.norm_hours_snapshot, Decimal("1.50"))
        self.assertEqual(item.hourly_rate_snapshot, Decimal("1000.00"))
        self.assertEqual(item.line_total, Decimal("3000.00"))

        self.service.norm_hours = Decimal("2.00")
        self.service.hourly_rate = Decimal("2000.00")
        self.service.save()
        item.refresh_from_db()

        self.assertEqual(item.line_total, Decimal("3000.00"))

    def test_work_order_part_keeps_price_snapshot(self):
        item = WorkOrderPart.objects.create(
            work_order=self.work_order,
            spare_part=self.spare_part,
            quantity=Decimal("2.000"),
        )
        self.assertEqual(item.unit_price_snapshot, Decimal("400.00"))
        self.assertEqual(item.line_total, Decimal("800.00"))

        self.spare_part.selling_price = Decimal("550.00")
        self.spare_part.save()
        item.refresh_from_db()

        self.assertEqual(item.line_total, Decimal("800.00"))

    def test_spare_part_available_quantity(self):
        self.assertEqual(self.spare_part.available_quantity, Decimal("7.000"))

    def test_purchase_request_item_line_total(self):
        request = PurchaseRequest.objects.create(
            number="PR-TEST-001",
            supplier_name="Тестовый поставщик",
        )
        item = PurchaseRequestItem.objects.create(
            purchase_request=request,
            spare_part=self.spare_part,
            quantity=Decimal("3.500"),
            unit_price=Decimal("200.00"),
        )

        self.assertEqual(item.line_total, Decimal("700.00"))

    def test_payment_default_status_is_pending(self):
        payment = Payment.objects.create(
            work_order=self.work_order,
            amount=Decimal("500.00"),
            method=Payment.Method.CASH,
        )

        self.assertEqual(payment.status, Payment.Status.PENDING)


class StockMovementAPITests(APITestCase):
    """Проверки складских операций через реальный REST endpoint."""

    url = "/api/stock-movements/"

    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="stock-test-user",
            password="test-password-123",
        )
        self.client.force_authenticate(user=self.user)

        client_obj = Client.objects.create(
            full_name="Клиент складского теста",
            phone="+79990000002",
        )
        vehicle = Vehicle.objects.create(
            client=client_obj,
            registration_number="ТST-002",
            vin="TESTVIN0000000002",
            brand="Test",
            model="Stock",
        )
        self.work_order = WorkOrder.objects.create(
            number="WO-STOCK-001",
            vehicle=vehicle,
        )
        self.spare_part = SparePart.objects.create(
            article="STOCK-TEST-001",
            name="Запчасть для складских тестов",
            unit=SparePart.Unit.PIECE,
            purchase_price=Decimal("100.00"),
            selling_price=Decimal("150.00"),
            stock_quantity=Decimal("10.000"),
            reserved_quantity=Decimal("0.000"),
        )

    def post_movement(self, movement_type, quantity, include_work_order=True):
        payload = {
            "spare_part": self.spare_part.pk,
            "movement_type": movement_type,
            "quantity": str(quantity),
            "comment": "Автоматический тест",
        }
        if include_work_order:
            payload["work_order"] = self.work_order.pk
        return self.client.post(self.url, payload, format="json")

    def add_existing_reservation(self, quantity=Decimal("4.000")):
        self.spare_part.reserved_quantity = quantity
        self.spare_part.save(update_fields=["reserved_quantity"])
        StockMovement.objects.create(
            spare_part=self.spare_part,
            work_order=self.work_order,
            movement_type=StockMovement.MovementType.RESERVATION,
            quantity=quantity,
            comment="Подготовленный резерв для теста",
        )

    def test_receipt_increases_stock_quantity(self):
        response = self.post_movement(
            StockMovement.MovementType.RECEIPT,
            "5.000",
            include_work_order=False,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.stock_quantity, Decimal("15.000"))
        self.assertEqual(self.spare_part.reserved_quantity, Decimal("0.000"))

    def test_reservation_increases_reserved_quantity(self):
        response = self.post_movement(
            StockMovement.MovementType.RESERVATION,
            "4.000",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.stock_quantity, Decimal("10.000"))
        self.assertEqual(self.spare_part.reserved_quantity, Decimal("4.000"))

    def test_reservation_cannot_exceed_available_stock(self):
        response = self.post_movement(
            StockMovement.MovementType.RESERVATION,
            "11.000",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.reserved_quantity, Decimal("0.000"))
        self.assertEqual(StockMovement.objects.count(), 0)

    def test_reservation_requires_work_order(self):
        response = self.post_movement(
            StockMovement.MovementType.RESERVATION,
            "1.000",
            include_work_order=False,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.reserved_quantity, Decimal("0.000"))

    def test_release_decreases_reserved_quantity(self):
        self.add_existing_reservation(Decimal("4.000"))

        response = self.post_movement(
            StockMovement.MovementType.RELEASE,
            "2.000",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.stock_quantity, Decimal("10.000"))
        self.assertEqual(self.spare_part.reserved_quantity, Decimal("2.000"))

    def test_release_cannot_exceed_reservation_for_order(self):
        self.add_existing_reservation(Decimal("4.000"))

        response = self.post_movement(
            StockMovement.MovementType.RELEASE,
            "5.000",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.reserved_quantity, Decimal("4.000"))
        self.assertEqual(StockMovement.objects.count(), 1)

    def test_issue_decreases_stock_and_reserved_quantities(self):
        self.add_existing_reservation(Decimal("4.000"))

        response = self.post_movement(
            StockMovement.MovementType.ISSUE,
            "3.000",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.stock_quantity, Decimal("7.000"))
        self.assertEqual(self.spare_part.reserved_quantity, Decimal("1.000"))

    def test_write_off_decreases_stock_without_changing_reserve(self):
        self.spare_part.reserved_quantity = Decimal("3.000")
        self.spare_part.save(update_fields=["reserved_quantity"])

        response = self.post_movement(
            StockMovement.MovementType.WRITE_OFF,
            "2.000",
            include_work_order=False,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.stock_quantity, Decimal("8.000"))
        self.assertEqual(self.spare_part.reserved_quantity, Decimal("3.000"))

    def test_write_off_cannot_use_reserved_stock(self):
        self.spare_part.reserved_quantity = Decimal("5.000")
        self.spare_part.save(update_fields=["reserved_quantity"])

        response = self.post_movement(
            StockMovement.MovementType.WRITE_OFF,
            "6.000",
            include_work_order=False,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.stock_quantity, Decimal("10.000"))
        self.assertEqual(StockMovement.objects.count(), 0)

    def test_zero_quantity_is_rejected(self):
        response = self.post_movement(
            StockMovement.MovementType.RECEIPT,
            "0.000",
            include_work_order=False,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.spare_part.refresh_from_db()
        self.assertEqual(self.spare_part.stock_quantity, Decimal("10.000"))
        self.assertEqual(StockMovement.objects.count(), 0)
