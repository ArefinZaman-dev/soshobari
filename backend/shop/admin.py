from django.contrib import admin, messages
from .models import *
from .services import move_stock, set_status, OrderError
admin.site.register([Category, DeliveryZone])
class VariantInline(admin.TabularInline):
    model, extra, readonly_fields = Variant, 1, ["stock"]
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display, inlines = ["name", "category", "published"], [VariantInline]
    prepopulated_fields = {"slug": ["name"]}
@admin.register(Variant)
class VariantAdmin(admin.ModelAdmin):
    list_display = ["sku", "__str__", "price", "stock"]
@admin.register(StockMovement)
class StockAdmin(admin.ModelAdmin):
    list_display = ["variant", "change", "reason", "created"]
    def has_change_permission(self, r, obj=None): return False
    def has_delete_permission(self, r, obj=None): return False
    def get_form(self, request, obj=None, **kw):
        form = super().get_form(request, obj, **kw)
        def clean(f):
            d = f.cleaned_data
            if d.get("variant") and d["variant"].stock + d.get("change", 0) < 0:
                from django.core.exceptions import ValidationError
                raise ValidationError("স্টক শূন্যের নিচে যেতে পারে না।")
            return d
        form.clean = clean
        return form
    def save_model(self, request, obj, form, change):
        move_stock(obj.variant_id, obj.change, obj.reason)
        obj.pk = StockMovement.objects.filter(variant=obj.variant).latest("id").pk
class Items(admin.TabularInline):
    model, can_delete, max_num = OrderItem, False, 0
    fields = readonly_fields = ["title", "price", "quantity"]
def action(status, label):
    def run(modeladmin, request, qs):
        for o in qs:
            try: set_status(o.pk, status)
            except OrderError as e: modeladmin.message_user(request, f"{o.number}: {e}", messages.ERROR)
    run.__name__, run.short_description = status, label
    return run
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["number", "name", "phone", "status", "total", "created"]
    list_filter, search_fields, inlines = ["status"], ["number", "phone"], [Items]
    readonly_fields = ["number", "key", "status", "delivery_charge", "total"]
    actions = [action(k, v) for k, v in Order.STATUS[1:]]
    def has_add_permission(self, r): return False
    def has_delete_permission(self, r, obj=None): return False
