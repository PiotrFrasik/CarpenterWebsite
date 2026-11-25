from rest_framework import generics

from .models import Service, SiteConfig
from .serializers import ServicesSerializer, SiteConfigSerializer


class SiteConfigView(generics.RetrieveAPIView):
    serializer_class = SiteConfigSerializer

    # No pk in the URL: get_solo() returns the only row (creates it if missing).
    def get_object(self):
        return SiteConfig.get_solo()


class ServicesView(generics.ListAPIView):
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServicesSerializer
