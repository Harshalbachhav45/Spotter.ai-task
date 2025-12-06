import requests
from django.conf import settings

def get_route(start, end):
    """
    Calls OpenRouteService and returns distance in miles and the raw route geometry.
    start = {"lat": ..., "lon": ...}
    end   = {"lat": ..., "lon": ...}
    """
    url = "https://api.openrouteservice.org/v2/directions/driving-car"
    headers = {
        "Authorization": settings.ROUTING_API_KEY,
        "Content-Type": "application/json",
    }

    payload = {
        "coordinates": [
            [start["lon"], start["lat"]],
            [end["lon"], end["lat"]],
        ]
    }

    resp = requests.post(url, json=payload, headers=headers, timeout=10)
    resp.raise_for_status()           # now we expect 200 OK
    data = resp.json()

    # ✅ Use 'routes' instead of 'features'
    route = data["routes"][0]
    summary = route["summary"]

    distance_meters = summary["distance"]      # e.g. 367345.2
    distance_miles = distance_meters / 1609.34

    # geometry is whatever ORS returns (encoded polyline or coordinates)
    geometry = route.get("geometry")

    return {
        "distance_miles": round(distance_miles, 2),
        "duration_seconds": summary["duration"],
        "geometry": geometry,
        "raw": data,     # keep full data for now (you can remove later)
    }
