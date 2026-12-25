from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from shop.models import *
from shop.services import move_stock

class Command(BaseCommand):
    help = "Demo data only. Prices, stock and charges are NOT real."
    def handle(self, *args, **options):
        if not settings.DEBUG: raise CommandError("Only for development (DEBUG=1).")
        cat, _ = Category.objects.get_or_create(name="ঐতিহ্যবাহী খাবার")
        for slug, name, label, price in [("mustard-oil", "সরিষার তেল", "১ লিটার", 320),
                ("chili", "মরিচের গুঁড়া", "৫০০ গ্রাম", 300), ("turmeric", "হলুদের গুঁড়া", "৫০০ গ্রাম", 250),
                ("naru", "নারকেলের নাড়ু", "১ প্যাক", 200)]:
            p, _ = Product.objects.get_or_create(slug=slug, defaults=dict(category=cat, name=name, published=True))
            v, new = Variant.objects.get_or_create(sku="DEMO-" + slug, defaults=dict(product=p, label=label, price=price))
            if new: move_stock(v.pk, 20, "DEMO স্টক")
        for slug, label, price in [("mustard-oil", "২ লিটার", 620), ("mustard-oil", "৫ লিটার", 1500),
                ("chili", "১০০ গ্রাম", 70), ("chili", "২৫০ গ্রাম", 160), ("turmeric", "১০০ গ্রাম", 60),
                ("turmeric", "২৫০ গ্রাম", 135), ("naru", "২ প্যাক", 390)]:
            p = Product.objects.get(slug=slug)
            v, new = Variant.objects.get_or_create(sku=f"DEMO-{slug}-{price}", defaults=dict(product=p, label=label, price=price))
            if new: move_stock(v.pk, 20, "DEMO স্টক")
        for name, charge in [("ঢাকা", 70), ("ঢাকার বাইরে", 130)]:
            DeliveryZone.objects.get_or_create(name=name, defaults={"charge": charge})
        self.stdout.write("Demo data ready")
