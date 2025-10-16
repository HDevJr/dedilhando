from rest_framework import serializers
from .models import AdSpot

class AdSpotSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdSpot
        fields = ["id", "title", "position", "image", "link_url", "html", "active", "created_at"]
