from django.urls import path

from . import views

app_name = "clinic"

urlpatterns = [
    path("sifarisler/", views.OrderListView.as_view(), name="order_list"),
    path("sifarisler/elave/", views.OrderCreateView.as_view(), name="order_create"),
    path("sifarisler/<int:pk>/", views.OrderDetailView.as_view(), name="order_detail"),
    path("sifarisler/<int:pk>/redakte/", views.OrderUpdateView.as_view(), name="order_update"),
    path(
        "sifarisler/<int:pk>/status/",
        views.OrderStatusUpdateView.as_view(),
        name="order_status_update",
    ),
    path("hesabatlar/", views.ReportView.as_view(), name="reports"),
    path("mal-qebulu/", views.GoodsReceiptListView.as_view(), name="goods_receipt_list"),
    path(
        "mal-qebulu/elave/",
        views.GoodsReceiptCreateView.as_view(),
        name="goods_receipt_create",
    ),
]
