from rest_framework import serializers as s, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import *
from .services import place_order, OrderError

class VariantS(s.ModelSerializer):
    image = s.SerializerMethodField()
    def get_image(self, v): return v.image.url if v.image else None
    class Meta: model, fields = Variant, ["id", "label", "sku", "price", "stock", "image"]
class ProductS(s.ModelSerializer):
    variants = VariantS(many=True)
    category = s.CharField(source="category.name")
    image = s.SerializerMethodField()
    def get_image(self, p): return p.image.url if p.image else None
    class Meta: model, fields = Product, ["name", "slug", "description", "category", "image", "variants"]
class Products(generics.ListAPIView):
    serializer_class = ProductS
    queryset = Product.objects.filter(published=True).prefetch_related("variants").order_by("id")

class Zones(APIView):
    def get(self, request):
        return Response(list(DeliveryZone.objects.filter(active=True).order_by("id").values("id", "name", "charge")))

class ItemS(s.Serializer):
    variant = s.IntegerField()
    quantity = s.IntegerField(min_value=1, max_value=100)
class CheckoutS(s.Serializer):
    key = s.UUIDField()
    zone_id = s.IntegerField()
    name = s.CharField(max_length=100)
    phone = s.RegexField(r"^01[3-9]\d{8}$", error_messages={"invalid": "সঠিক মোবাইল নম্বর দিন।"})
    district = s.CharField(max_length=60)
    upazila = s.CharField(max_length=60)
    address = s.CharField(max_length=500)
    items = ItemS(many=True, allow_empty=False, max_length=30)

STATUS_BN = dict([("pending", "অপেক্ষমাণ"), ("confirmed", "নিশ্চিত"), ("shipped", "পাঠানো হয়েছে"),
              ("delivered", "ডেলিভারি সম্পন্ন"), ("cancelled", "বাতিল")])

def summary(o):
    return {"number": o.number, "status": STATUS_BN[o.status], "total": str(o.total), "payment": "ক্যাশ অন ডেলিভারি"}

class Checkout(APIView):
    def post(self, request):
        data = CheckoutS(data=request.data)
        data.is_valid(raise_exception=True)
        try: return Response(summary(place_order(**data.validated_data)), status=201)
        except OrderError as e: return Response({"error": str(e)}, status=409)

class Track(APIView):
    def post(self, request):
        o = Order.objects.filter(number=str(request.data.get("number", "")), phone=str(request.data.get("phone", ""))).first()
        return Response(summary(o)) if o else Response({"error": "অর্ডার পাওয়া যায়নি।"}, status=404)
