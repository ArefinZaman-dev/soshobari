from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from shop import api
urlpatterns = [path("api/zones/", api.Zones.as_view()), path("admin/", admin.site.urls), path("api/products/", api.Products.as_view()),
    path("api/orders/", api.Checkout.as_view()), path("api/orders/track/", api.Track.as_view())]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
