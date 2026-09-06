from math import radians, sin, cos, sqrt, atan2, isfinite

def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance in kilometers between two points 
    on the earth (specified in decimal degrees).
    Returns float('inf') if any coordinate is None, non-numeric, or out of range.
    """
    if None in (lat1, lon1, lat2, lon2):
        return float('inf')
        
    try:
        lat1, lon1, lat2, lon2 = map(float, [lat1, lon1, lat2, lon2])
        if not (isfinite(lat1) and isfinite(lon1) and isfinite(lat2) and isfinite(lon2)):
            return float('inf')
        if not (-90.0 <= lat1 <= 90.0 and -180.0 <= lon1 <= 180.0 and -90.0 <= lat2 <= 90.0 and -180.0 <= lon2 <= 180.0):
            return float('inf')

        R = 6371.0 # Radius of the earth in km

        dlat = radians(lat2 - lat1)
        dlon = radians(lon2 - lon1)

        a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        return R * c
    except Exception:
        return float('inf')

