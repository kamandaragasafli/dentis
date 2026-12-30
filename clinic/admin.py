from django.contrib import admin

from .models import GoodsReceipt, Order, Patient, StockItem


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "created_at")
    search_fields = ("full_name", "phone")


@admin.register(StockItem)
class StockItemAdmin(admin.ModelAdmin):
    list_display = ("name", "unit", "quantity")
    search_fields = ("name",)


@admin.register(GoodsReceipt)
class GoodsReceiptAdmin(admin.ModelAdmin):
    list_display = ("stock_item", "quantity", "supplier", "cost", "received_date", "received_by")
    list_filter = ("supplier", "received_date")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "service_name", "price", "status", "doctor", "created_at")
    list_filter = ("status", "doctor")
    search_fields = ("patient__full_name", "service_name")
