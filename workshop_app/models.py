from django.conf import settings
from django.db import models
from decimal import Decimal
from django.core.validators import MinValueValidator

class Client(models.Model):

    full_name = models.CharField(
        max_length=200,
        verbose_name="ФИО клиента"
    )

    phone = models.CharField(
        max_length=30,
        verbose_name="Телефон"
    )

    email = models.EmailField(
        blank=True,
        verbose_name="Электронная почта"
    )

    address = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Адрес"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата регистрации"
    )

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
class Vehicle(models.Model):

    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="vehicles",
        verbose_name="Владелец"
    )

    registration_number = models.CharField(
        max_length=15,
        unique=True,
        verbose_name="Государственный номер"
    )

    vin = models.CharField(
        max_length=17,
        unique=True,
        verbose_name="VIN"
    )

    brand = models.CharField(
        max_length=80,
        verbose_name="Марка"
    )

    model = models.CharField(
        max_length=80,
        verbose_name="Модель"
    )

    year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name="Год выпуска"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата регистрации"
    )

    def __str__(self):
        return f"{self.brand} {self.model} ({self.registration_number})"

    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"

class Employee(models.Model):

    class Position(models.TextChoices):

        SERVICE_ADVISOR = "service_advisor", "Мастер-приёмщик"

        MECHANIC = "mechanic", "Автомеханик"

        STOREKEEPER = "storekeeper", "Кладовщик"

        ACCOUNTANT = "accountant", "Бухгалтер"

        MANAGER = "manager", "Управляющий"
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employee_profile",
        verbose_name="Учётная запись"
    )

    full_name = models.CharField(
        max_length=200,
        verbose_name="ФИО сотрудника"
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Телефон"
    )

    position = models.CharField(
        max_length=30,
        choices=Position.choices,
        verbose_name="Должность"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Работает"
    )

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
class RepairBay(models.Model):

    number = models.PositiveSmallIntegerField(
        unique=True,
        verbose_name="Номер поста"
    )

    description = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Описание"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Действует"
    )

    def __str__(self):
        return f"Ремонтный пост №{self.number}"

    class Meta:
        verbose_name = "Ремонтный пост"
        verbose_name_plural = "Ремонтные посты"
        ordering = ["number"]

class Service(models.Model):

    name = models.CharField(
        max_length=150,
        verbose_name="Название услуги"
    )

    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )

    norm_hours = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        verbose_name="Норма времени (часы)"
    )

    hourly_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Стоимость нормо-часа"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Активна"
    )

    def __str__(self):
        return self.name

    @property
    def calculated_cost(self) -> Decimal:
        return self.norm_hours * self.hourly_rate

    class Meta:
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"
        ordering = ["name"]

class WorkOrder(models.Model):

    class Status(models.TextChoices):

        NEW = "new", "Новый"

        DIAGNOSTICS = "diagnostics", "Диагностика"

        IN_PROGRESS = "in_progress", "В работе"

        WAITING_PARTS = "waiting_parts", "Ожидает запчасти"

        COMPLETED = "completed", "Завершён"

        CANCELLED = "cancelled", "Отменён"

    number = models.CharField(
        max_length=30,
        unique=True,
        verbose_name="Номер заказа"
    )

    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT,
        related_name="work_orders",
        verbose_name="Автомобиль"
    )

    service_advisor = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="orders_as_advisor",
        verbose_name="Мастер-приёмщик"
    )

    mechanic = models.ForeignKey(
        Employee,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="orders_as_mechanic",
        verbose_name="Автомеханик"
    )

    repair_bay = models.ForeignKey(
        RepairBay,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="work_orders",
        verbose_name="Ремонтный пост"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    planned_completion = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Планируемое завершение"
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Фактическое завершение"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        verbose_name="Статус"
    )

    discount_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Скидка (%)"
    )

    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий"
    )

    def __str__(self):
        return f"Заказ №{self.number}"

    class Meta:
        verbose_name = "Заказ-наряд"
        verbose_name_plural = "Заказы-наряды"
        ordering = ["-created_at"]

    @property
    def services_total(self) -> Decimal:
        return sum(
            (item.line_total for item in self.service_items.all()),
            Decimal("0.00")
        ).quantize(Decimal("0.01"))

    @property
    def parts_total(self) -> Decimal:
        return sum(
            (item.line_total for item in self.parts.all()),
            Decimal("0.00")
        ).quantize(Decimal("0.01"))

    @property
    def subtotal(self) -> Decimal:
        return self.services_total + self.parts_total

    @property
    def discount_amount(self) -> Decimal:
        return (
            self.subtotal * self.discount_percent / Decimal("100")
        ).quantize(Decimal("0.01"))

    @property
    def total_cost(self) -> Decimal:
        return self.subtotal - self.discount_amount

class WorkOrderService(models.Model):

    work_order = models.ForeignKey(
        WorkOrder,
        on_delete=models.CASCADE,
        related_name="service_items",
        verbose_name="Заказ-наряд"
    )

    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        verbose_name="Услуга"
    )

    quantity = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Количество"
    )

    norm_hours_snapshot = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Нормо-часы на момент заказа"
    )

    hourly_rate_snapshot = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Стоимость нормо-часа на момент заказа"
    )

    def save(self, *args, **kwargs):

        if self.service_id:

            if self.norm_hours_snapshot is None:
                self.norm_hours_snapshot = self.service.norm_hours

            if self.hourly_rate_snapshot is None:
                self.hourly_rate_snapshot = self.service.hourly_rate

        super().save(*args, **kwargs)

    @property
    def line_total(self) -> Decimal:

        if (
            self.norm_hours_snapshot is None
            or self.hourly_rate_snapshot is None
        ):
            return Decimal("0.00")

        return (
            self.quantity
            * self.norm_hours_snapshot
            * self.hourly_rate_snapshot
        ).quantize(Decimal("0.01"))

    def __str__(self):

        return f"{self.service.name} — {self.work_order.number}"

    class Meta:

        verbose_name = "Работа в заказе"

        verbose_name_plural = "Работы в заказах"

        constraints = [
            models.UniqueConstraint(
                fields=["work_order", "service"],
                name="unique_service_in_work_order"
            )
        ]
class SparePart(models.Model):

    class Unit(models.TextChoices):

        PIECE = "piece", "Штука"

        LITER = "liter", "Литр"

        KG = "kg", "Килограмм"

        SET = "set", "Комплект"

    article = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Артикул"
    )

    name = models.CharField(
        max_length=200,
        verbose_name="Название запчасти"
    )

    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )

    unit = models.CharField(
        max_length=10,
        choices=Unit.choices,
        default=Unit.PIECE,
        verbose_name="Единица измерения"
    )

    purchase_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Закупочная цена"
    )

    selling_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Цена продажи"
    )

    stock_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        verbose_name="Фактический остаток"
    )

    reserved_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        verbose_name="Зарезервировано"
    )

    minimum_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        verbose_name="Минимальный остаток"
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Активна"
    )

    @property
    def available_quantity(self) -> Decimal:
        return self.stock_quantity - self.reserved_quantity

    def __str__(self):
        return f"{self.article} — {self.name}"

    class Meta:
        verbose_name = "Запчасть"
        verbose_name_plural = "Запчасти"
        ordering = ["name"]

class WorkOrderPart(models.Model):

    work_order = models.ForeignKey(
        WorkOrder,
        on_delete=models.CASCADE,
        related_name="parts",
        verbose_name="Заказ-наряд"
    )

    spare_part = models.ForeignKey(
        SparePart,
        on_delete=models.PROTECT,
        related_name="work_order_items",
        verbose_name="Запчасть"
    )

    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        verbose_name="Количество"
    )

    unit_price_snapshot = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Цена на момент заказа"
    )

    def save(self, *args, **kwargs):

        if self.unit_price_snapshot is None:
            self.unit_price_snapshot = self.spare_part.selling_price

        super().save(*args, **kwargs)

    @property
    def line_total(self) -> Decimal:

        if self.unit_price_snapshot is None:
            return Decimal("0.00")

        return (
            self.quantity * self.unit_price_snapshot
        ).quantize(Decimal("0.01"))

    def __str__(self):
        return f"{self.spare_part.name} — {self.work_order.number}"

    class Meta:
        verbose_name = "Запчасть в заказе"
        verbose_name_plural = "Запчасти в заказах"

        constraints = [
            models.UniqueConstraint(
                fields=["work_order", "spare_part"],
                name="unique_part_in_work_order"
            )
        ]

class StockMovement(models.Model):

    class MovementType(models.TextChoices):

        RECEIPT = "receipt", "Поступление"

        RESERVATION = "reservation", "Резервирование"

        RELEASE = "release", "Снятие резерва"

        ISSUE = "issue", "Выдача в ремонт"

        WRITE_OFF = "write_off", "Списание"

    spare_part = models.ForeignKey(
        SparePart,
        on_delete=models.PROTECT,
        related_name="movements",
        verbose_name="Запчасть"
    )

    movement_type = models.CharField(
        max_length=20,
        choices=MovementType.choices,
        verbose_name="Тип операции"
    )

    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        verbose_name="Количество"
    )

    work_order = models.ForeignKey(
        WorkOrder,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="stock_movements",
        verbose_name="Заказ-наряд"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата операции"
    )

    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий"
    )

    def __str__(self):
        return (
            f"{self.spare_part.name}: "
            f"{self.get_movement_type_display()}"
        )

    class Meta:
        verbose_name = "Складская операция"
        verbose_name_plural = "Складские операции"
        ordering = ["-created_at"]

class PurchaseRequest(models.Model):

    class Status(models.TextChoices):

        DRAFT = "draft", "Черновик"

        SENT = "sent", "Отправлена поставщику"

        PARTIALLY_RECEIVED = "partially_received", "Частично получена"

        RECEIVED = "received", "Получена"

        CANCELLED = "cancelled", "Отменена"

    number = models.CharField(
        max_length=30,
        unique=True,
        verbose_name="Номер заявки"
    )

    supplier_name = models.CharField(
        max_length=200,
        verbose_name="Поставщик"
    )

    created_by = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="purchase_requests",
        verbose_name="Ответственный сотрудник"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    expected_delivery = models.DateField(
        null=True,
        blank=True,
        verbose_name="Ожидаемая дата поставки"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        verbose_name="Статус"
    )

    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий"
    )

    def __str__(self):
        return f"Заявка на закупку №{self.number}"

    class Meta:
        verbose_name = "Заявка на закупку"
        verbose_name_plural = "Заявки на закупку"
        ordering = ["-created_at"]

class PurchaseRequestItem(models.Model):

    purchase_request = models.ForeignKey(
        PurchaseRequest,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Заявка на закупку"
    )

    spare_part = models.ForeignKey(
        SparePart,
        on_delete=models.PROTECT,
        related_name="purchase_items",
        verbose_name="Запчасть"
    )

    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        validators=[
            MinValueValidator(Decimal("0.001"))
        ],
        verbose_name="Количество"
    )

    received_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=Decimal("0.000"),
        validators=[
            MinValueValidator(Decimal("0.000"))
        ],
        verbose_name="Полученное количество"
    )

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00"))
        ],
        verbose_name="Закупочная цена"
    )

    @property
    def line_total(self) -> Decimal:

        return (
            self.quantity * self.unit_price
        ).quantize(Decimal("0.01"))

    def __str__(self):
        return (
            f"{self.spare_part.name} — "
            f"{self.purchase_request.number}"
        )

    class Meta:

        verbose_name = "Позиция заявки"

        verbose_name_plural = "Позиции заявок"

        constraints = [
            models.UniqueConstraint(
                fields=["purchase_request", "spare_part"],
                name="unique_part_in_purchase_request"
            )
        ]

class Payment(models.Model):

    class Method(models.TextChoices):

        CASH = "cash", "Наличные"

        CARD = "card", "Банковская карта"

        BANK_TRANSFER = "bank_transfer", "Безналичный перевод"

    class Status(models.TextChoices):

        PENDING = "pending", "Ожидает оплаты"

        PAID = "paid", "Оплачено"

        REFUNDED = "refunded", "Возвращено"

    work_order = models.ForeignKey(
        WorkOrder,
        on_delete=models.PROTECT,
        related_name="payments",
        verbose_name="Заказ-наряд"
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ],
        verbose_name="Сумма оплаты"
    )

    method = models.CharField(
        max_length=20,
        choices=Method.choices,
        verbose_name="Способ оплаты"
    )

    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Статус оплаты"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Дата оплаты"
    )

    transaction_reference = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Номер транзакции"
    )

    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий"
    )

    def __str__(self):
        return (
            f"Оплата заказа №{self.work_order.number}: "
            f"{self.amount} руб."
        )

    class Meta:
        verbose_name = "Платёж"
        verbose_name_plural = "Платежи"
        ordering = ["-created_at"]