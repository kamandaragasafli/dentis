from datetime import timedelta

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q, Sum
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView

from .forms import (
    GoodsReceiptForm,
    OrderFilterForm,
    OrderForm,
    OrderStatusForm,
    ReportFilterForm,
)
from .models import GoodsReceipt, Order, StockItem

# ---------------------------------------------------------------------------
# Sifarişlər (Orders)
# ---------------------------------------------------------------------------


class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "clinic/order_list.html"
    context_object_name = "orders"
    paginate_by = 25

    def get_queryset(self):
        qs = Order.objects.select_related("patient", "doctor")
        self.filter_form = OrderFilterForm(self.request.GET or None)
        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data
            if data.get("status"):
                qs = qs.filter(status=data["status"])
            if data.get("date_from"):
                qs = qs.filter(created_at__date__gte=data["date_from"])
            if data.get("date_to"):
                qs = qs.filter(created_at__date__lte=data["date_to"])
            if data.get("q"):
                qs = qs.filter(
                    Q(patient__full_name__icontains=data["q"])
                    | Q(service_name__icontains=data["q"])
                )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["filter_form"] = self.filter_form
        return ctx


class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = "clinic/order_detail.html"
    context_object_name = "order"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["status_form"] = OrderStatusForm(instance=self.object)
        return ctx


class OrderCreateView(LoginRequiredMixin, CreateView):
    model = Order
    form_class = OrderForm
    template_name = "clinic/order_form.html"
    success_url = reverse_lazy("clinic:order_list")


class OrderUpdateView(LoginRequiredMixin, UpdateView):
    model = Order
    form_class = OrderForm
    template_name = "clinic/order_form.html"
    success_url = reverse_lazy("clinic:order_list")


class OrderStatusUpdateView(LoginRequiredMixin, UpdateView):
    """Small dedicated endpoint behind the status form on the order detail page."""

    model = Order
    form_class = OrderStatusForm
    template_name = "clinic/_order_status_form.html"

    def get_success_url(self):
        return self.object.get_absolute_url()


# ---------------------------------------------------------------------------
# Mal qəbulu (Goods receipt)
# ---------------------------------------------------------------------------


class GoodsReceiptListView(LoginRequiredMixin, ListView):
    model = GoodsReceipt
    template_name = "clinic/goods_receipt_list.html"
    context_object_name = "receipts"
    paginate_by = 25
    queryset = GoodsReceipt.objects.select_related("stock_item", "received_by")


class GoodsReceiptCreateView(LoginRequiredMixin, CreateView):
    model = GoodsReceipt
    form_class = GoodsReceiptForm
    template_name = "clinic/goods_receipt_form.html"
    success_url = reverse_lazy("clinic:goods_receipt_list")

    def form_valid(self, form):
        form.instance.received_by = self.request.user
        return super().form_valid(form)


# ---------------------------------------------------------------------------
# Hesabatlar (Reports)
# ---------------------------------------------------------------------------


class ReportView(LoginRequiredMixin, TemplateView):
    template_name = "clinic/reports.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        form = ReportFilterForm(self.request.GET or None)

        today = timezone.localdate()
        date_from, date_to = today - timedelta(days=30), today
        if form.is_valid():
            date_from = form.cleaned_data.get("date_from") or date_from
            date_to = form.cleaned_data.get("date_to") or date_to

        orders = Order.objects.filter(created_at__date__range=(date_from, date_to))
        receipts = GoodsReceipt.objects.filter(received_date__range=(date_from, date_to))

        ctx.update(
            {
                "filter_form": form,
                "date_from": date_from,
                "date_to": date_to,
                "total_orders": orders.count(),
                "completed_orders": orders.filter(status=Order.Status.DONE).count(),
                "total_revenue": orders.filter(status=Order.Status.DONE).aggregate(
                    total=Sum("price")
                )["total"]
                or 0,
                "orders_by_status": orders.values("status")
                .annotate(count=Count("id"))
                .order_by("status"),
                "total_goods_cost": receipts.aggregate(total=Sum("cost"))["total"] or 0,
                "low_stock_items": StockItem.objects.filter(quantity__lte=5).order_by(
                    "quantity"
                ),
                "top_services": orders.values("service_name")
                .annotate(count=Count("id"), revenue=Sum("price"))
                .order_by("-count")[:8],
            }
        )
        return ctx
