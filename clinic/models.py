from django.conf import settings
from django.db import models
from django.urls import reverse


class Patient(models.Model):
    full_name = models.CharField("Ad, soyad", max_length=150)
    phone = models.CharField("Telefon", max_length=20, blank=True)
    note = models.TextField("Qeyd", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Pasiyent"
        verbose_name_plural = "Pasiyentlər"
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class StockItem(models.Model):
    """Minimal inventory record — quantity is kept in sync by GoodsReceipt.save()."""

    name = models.CharField("Material adı", max_length=150, unique=True)
    unit = models.CharField("Ölçü vahidi", max_length=20, default="ədəd")
    quantity = models.DecimalField("Mövcud miqdar", max_digits=10, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Material"
        verbose_name_plural = "Materiallar"
        ordering = ["name"]

    def __str__(self):
        return self.name


class GoodsReceipt(models.Model):
    """Mal qəbulu — a single incoming-stock log entry."""

    stock_item = models.ForeignKey(
        StockItem, verbose_name="Material", on_delete=models.PROTECT, related_name="receipts"
    )
    quantity = models.DecimalField("Miqdar", max_digits=10, decimal_places=2)
    supplier = models.CharField("Təchizatçı", max_length=150)
    cost = models.DecimalField("Dəyər (AZN)", max_digits=10, decimal_places=2)
    received_date = models.DateField("Qəbul tarixi")
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Qəbul edən",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="goods_receipts",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Mal qəbulu"
        verbose_name_plural = "Mal qəbulu"
        ordering = ["-received_date", "-created_at"]

    def __str__(self):
        return f"{self.stock_item} — {self.quantity} {self.stock_item.unit}"

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        super().save(*args, **kwargs)
        if is_new:
            # Keep StockItem.quantity as a running total; adjust here only on first save.
            StockItem.objects.filter(pk=self.stock_item_id).update(
                quantity=models.F("quantity") + self.quantity
            )


class Order(models.Model):
    """Sifarişlər — a patient order / treatment line."""

    class Status(models.TextChoices):
        NEW = "new", "Yeni"
        IN_PROGRESS = "in_progress", "İcra olunur"
        DONE = "done", "Tamamlandı"
        CANCELLED = "cancelled", "Ləğv edildi"

    patient = models.ForeignKey(
        Patient, verbose_name="Pasiyent", on_delete=models.PROTECT, related_name="orders"
    )
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Həkim",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    service_name = models.CharField("Xidmət", max_length=200)
    price = models.DecimalField("Qiymət (AZN)", max_digits=10, decimal_places=2)
    status = models.CharField(
        "Status", max_length=20, choices=Status.choices, default=Status.NEW
    )
    notes = models.TextField("Qeyd", blank=True)
    created_at = models.DateTimeField("Yaradılma tarixi", auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Sifariş"
        verbose_name_plural = "Sifarişlər"
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} — {self.patient} — {self.service_name}"

    def get_absolute_url(self):
        return reverse("clinic:order_detail", args=[self.pk])
