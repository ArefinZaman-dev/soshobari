import uuid
from django.db import models, transaction
from django.core.validators import MinValueValidator

def money(**kw):
    return models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], **kw)

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self): return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, models.PROTECT)
    name = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, allow_unicode=True)
    description = models.TextField(blank=True)
    published = models.BooleanField(default=False)
    image = models.ImageField(upload_to="products", blank=True)
    def __str__(self): return self.name

class Variant(models.Model):
    product = models.ForeignKey(Product, models.PROTECT, related_name="variants")
    label = models.CharField(max_length=50, help_text="যেমন: ৫০০ গ্রাম, ১ লিটার")
    sku = models.CharField(max_length=40, unique=True)
    price = money()
    stock = models.PositiveIntegerField(default=0, editable=False)
    image = models.ImageField(upload_to="sizes", blank=True)
    def __str__(self): return f"{self.product} - {self.label}"

class StockMovement(models.Model):
    variant = models.ForeignKey(Variant, models.PROTECT)
    change = models.IntegerField()
    reason = models.CharField(max_length=200)
    created = models.DateTimeField(auto_now_add=True)

class DeliveryZone(models.Model):
    name = models.CharField(max_length=80, unique=True)
    charge = money()
    active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Order(models.Model):
    STATUS = [(k, k.title()) for k in ("pending", "confirmed", "shipped", "delivered", "cancelled")]
    number = models.CharField(max_length=20, unique=True)
    key = models.UUIDField(unique=True, default=uuid.uuid4)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=14)
    district = models.CharField(max_length=60)
    upazila = models.CharField(max_length=60)
    address = models.TextField()
    status = models.CharField(max_length=12, choices=STATUS, default="pending")
    delivery_charge = money()
    total = money(default=0)
    created = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, models.PROTECT, related_name="items")
    variant = models.ForeignKey(Variant, models.PROTECT)
    title = models.CharField(max_length=220)
    price = money()
    quantity = models.PositiveIntegerField()

class StatusHistory(models.Model):
    order = models.ForeignKey(Order, models.CASCADE, related_name="history")
    status = models.CharField(max_length=12)
    created = models.DateTimeField(auto_now_add=True)
