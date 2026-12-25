from pathlib import Path
def patch(path, mark, old, new):
    p = Path(path); t = p.read_text(encoding="utf-8")
    if mark in t: return print("already done:", path)
    if old not in t: raise SystemExit("Could not update " + path + ". Send this message in chat.")
    p.write_text(t.replace(old, new, 1), encoding="utf-8"); print("updated:", path)
S = "stock = models.PositiveIntegerField(default=0, editable=False)"
patch("backend/shop/models.py", 'upload_to="sizes"', S, S + '\n    image = models.ImageField(upload_to="sizes", blank=True)')
patch("backend/shop/api.py", "class VariantS(s.ModelSerializer):\n    image", 'class VariantS(s.ModelSerializer):\n    class Meta: model, fields = Variant, ["id", "label", "sku", "price", "stock"]',
      'class VariantS(s.ModelSerializer):\n    image = s.SerializerMethodField()\n    def get_image(self, v): return v.image.url if v.image else None\n    class Meta: model, fields = Variant, ["id", "label", "sku", "price", "stock", "image"]')
