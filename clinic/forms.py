from django import forms

from .models import GoodsReceipt, Order, Patient, StockItem


class BootstrapFormMixin:
    """Applies Bootstrap 5 field classes automatically so templates stay plain {{ field }}."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            existing = field.widget.attrs.get("class", "")
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = f"{existing} form-check-input".strip()
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = f"{existing} form-select".strip()
            else:
                field.widget.attrs["class"] = f"{existing} form-control".strip()


class PatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Patient
        fields = ["full_name", "phone", "note"]


class OrderForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ["patient", "doctor", "service_name", "price", "status", "notes"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}


class OrderStatusForm(BootstrapFormMixin, forms.ModelForm):
    """Used for the dedicated status-only update endpoint on the order detail page."""

    class Meta:
        model = Order
        fields = ["status"]


class OrderFilterForm(BootstrapFormMixin, forms.Form):
    STATUS_CHOICES = [("", "Hamısı")] + list(Order.Status.choices)

    status = forms.ChoiceField(choices=STATUS_CHOICES, required=False, label="Status")
    date_from = forms.DateField(
        required=False, label="Tarixdən", widget=forms.DateInput(attrs={"type": "date"})
    )
    date_to = forms.DateField(
        required=False, label="Tarixədək", widget=forms.DateInput(attrs={"type": "date"})
    )
    q = forms.CharField(
        required=False,
        label="Axtarış",
        widget=forms.TextInput(attrs={"placeholder": "Pasiyent və ya xidmət..."}),
    )


class GoodsReceiptForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = GoodsReceipt
        fields = ["stock_item", "quantity", "supplier", "cost", "received_date"]
        widgets = {"received_date": forms.DateInput(attrs={"type": "date"})}


class StockItemForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = StockItem
        fields = ["name", "unit", "quantity"]


class ReportFilterForm(BootstrapFormMixin, forms.Form):
    date_from = forms.DateField(
        required=False, label="Tarixdən", widget=forms.DateInput(attrs={"type": "date"})
    )
    date_to = forms.DateField(
        required=False, label="Tarixədək", widget=forms.DateInput(attrs={"type": "date"})
    )
