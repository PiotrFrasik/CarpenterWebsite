from django.urls import path

from .views import SlotsView

urlpatterns = [
    path("slots/", SlotsView.as_view(), name="slots"),
]
