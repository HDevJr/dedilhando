from rest_framework import viewsets, permissions
from .models import AdSpot
from .serializers import AdSpotSerializer

class AdSpotViewSet(viewsets.ModelViewSet):
    queryset = AdSpot.objects.filter(active=True)
    serializer_class = AdSpotSerializer
