from .models import AdSpot

def adspots(request):
    spots = {}
    for ad in AdSpot.objects.filter(active=True):
        spots[ad.position] = ad
    return {"ADSPOTS": spots}
