from django.urls import path

from .views import ServicesView, SiteConfigView

urlpatterns = [
    path("site-config/", SiteConfigView.as_view(), name="site-config"),
    path("services/", ServicesView.as_view(), name="services"),
]
