from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import RouteRequestSerializer
from .route_service import get_route

from .fuel_data import get_average_price
from .fuel_data import get_average_price

PRICE_PER_GALLON = get_average_price()


VEHICLE_RANGE_MILES = 500.0
MPG = 10.0
PRICE_PER_GALLON = get_average_price() 

class RoutePlanView(APIView):
    def post(self, request):
        serializer = RouteRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        start_lat = serializer.validated_data["start_lat"]
        start_lon = serializer.validated_data["start_lon"]
        end_lat = serializer.validated_data["end_lat"]
        end_lon = serializer.validated_data["end_lon"]

        # 1) Get route info from OpenRouteService
        route = get_route(
            {"lat": start_lat, "lon": start_lon},
            {"lat": end_lat,  "lon": end_lon},
        )
        distance_miles = route["distance_miles"]

        # 2) Fuel usage
        gallons_needed = distance_miles / MPG
        total_cost = gallons_needed * PRICE_PER_GALLON

        # 3) Rough number of fuel stops (starting with full tank)
        # Each full tank covers 500 miles
        if distance_miles <= VEHICLE_RANGE_MILES:
            num_stops = 0
        else:
            # naive: how many times we exceed 500 miles
            # e.g. 900 miles -> 1 stop, 1300 -> 2 stops, etc.
            import math
            num_stops = math.ceil(distance_miles / VEHICLE_RANGE_MILES) - 1

        response_data = {
            "distance_miles": distance_miles,
            "duration_seconds": route["duration_seconds"],
            "geometry": route["geometry"],     # for drawing the route on a map
            "fuel": {
                "mpg": MPG,
                "vehicle_range_miles": VEHICLE_RANGE_MILES,
                "gallons_needed": round(gallons_needed, 2),
                "price_per_gallon": PRICE_PER_GALLON,
                "estimated_total_cost": round(total_cost, 2),
                "estimated_number_of_stops": int(num_stops),
            },
        }

        return Response(response_data, status=status.HTTP_200_OK)
