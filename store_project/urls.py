"""Main URL configuration: every address is handled by the shop app."""

from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("", include("shop.urls")),
]

# While developing, Django serves the uploaded photos from the media folder.
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
