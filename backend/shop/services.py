import secrets
from django.db import transaction, IntegrityError
from django.db.models import F
from .models import *

class OrderError(Exception): pass

def move_stock(variant_id, change, reason):
    with transaction.atomic():
        rows = Variant.objects.filter(pk=variant_id, stock__gte=max(-change, 0)).update(stock=F("stock") + change)
        if not rows: raise OrderError("পর্যাপ্ত স্টক নেই।")
        StockMovement.objects.create(variant_id=variant_id, change=change, reason=reason)

def _existing(key, phone):
    o = Order.objects.filter(key=key).first()
    if o and o.phone != phone: raise OrderError("অনুরোধটি গ্রহণ করা যায়নি।")
    return o

def place_order(*, key, zone_id, items, **customer):
    if old := _existing(key, customer["phone"]): return old
    wanted = {}
    for i in items: wanted[i["variant"]] = wanted.get(i["variant"], 0) + i["quantity"]
    try:
        with transaction.atomic():
            zone = DeliveryZone.objects.filter(pk=zone_id, active=True).first()
            if not zone: raise OrderError("ডেলিভারি এলাকা সঠিক নয়।")
            order = Order.objects.create(key=key, number="SB-" + secrets.token_hex(5).upper(),
                                         delivery_charge=zone.charge, **customer)
            total = zone.charge
            for vid, qty in sorted(wanted.items()):
                v = Variant.objects.filter(pk=vid, product__published=True).first()
                if not v: raise OrderError("পণ্যটি পাওয়া যাচ্ছে না।")
                move_stock(vid, -qty, f"অর্ডার {order.number}")
                OrderItem.objects.create(order=order, variant=v, title=str(v), price=v.price, quantity=qty)
                total += v.price * qty
            order.total = total
            order.save(update_fields=["total"])
            StatusHistory.objects.create(order=order, status="pending")
            return order
    except IntegrityError:
        if old := _existing(key, customer["phone"]): return old
        raise

NEXT = {"pending": {"confirmed", "cancelled"}, "confirmed": {"shipped", "cancelled"}, "shipped": {"delivered"}}

@transaction.atomic
def set_status(order_id, status):
    o = Order.objects.select_for_update().get(pk=order_id)
    if status not in NEXT.get(o.status, ()): raise OrderError("এই স্ট্যাটাস পরিবর্তন অনুমোদিত নয়।")
    if status == "cancelled":
        for i in o.items.all(): move_stock(i.variant_id, i.quantity, f"বাতিল {o.number}")
    o.status = status
    o.save(update_fields=["status"])
    StatusHistory.objects.create(order=o, status=status)
