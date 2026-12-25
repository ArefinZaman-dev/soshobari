import uuid
from django.test import TestCase
from .models import *
from .services import set_status

class OrderTests(TestCase):
    def setUp(self):
        p = Product.objects.create(category=Category.objects.create(name="test"), name="test", slug="t", published=True)
        self.v = Variant.objects.create(product=p, label="1", sku="T1", price=100, stock=2)
        self.z = DeliveryZone.objects.create(name="test", charge=50)
    def buy(self, qty=1, key=None, **extra):
        body = dict(key=str(key or uuid.uuid4()), zone_id=self.z.id, name="a", phone="01712345678", district="d",
                    upazila="u", address="x", items=[{"variant": self.v.id, "quantity": qty}], **extra)
        return self.client.post("/api/orders/", body, content_type="application/json")
    def stock(self): self.v.refresh_from_db(); return self.v.stock
    def test_backend_price(self):
        r = self.buy(2, total=1); self.assertEqual((r.status_code, r.json()["total"]), (201, "250.00"))
    def test_no_oversell_and_rollback(self):
        self.assertEqual(self.buy(3).status_code, 409)
        self.assertEqual((self.stock(), Order.objects.count()), (2, 0))
    def test_duplicate_checkout(self):
        k = uuid.uuid4(); a, b = self.buy(key=k), self.buy(key=k)
        self.assertEqual(a.json()["number"], b.json()["number"]); self.assertEqual(self.stock(), 1)
    def test_cancel_restores(self):
        self.buy(2); set_status(Order.objects.get().id, "cancelled"); self.assertEqual(self.stock(), 2)
    def test_tracking_needs_phone(self):
        n = self.buy().json()["number"]
        r = self.client.post("/api/orders/track/", {"number": n, "phone": "01800000000"})
        self.assertEqual(r.status_code, 404)
    def test_admin_requires_login(self):
        self.assertEqual(self.client.get("/admin/shop/order/").status_code, 302)
