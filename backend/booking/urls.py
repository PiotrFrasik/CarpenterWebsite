from django.urls import path

from .views import InquiryCreateView, SlotsView

urlpatterns = [
    path("slots/", SlotsView.as_view(), name="slots"),
    path("inquiries/", InquiryCreateView.as_view(), name="inquiries"),
]
