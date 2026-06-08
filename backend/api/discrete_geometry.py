import math

LAT_MIN = 12.30
LNG_MIN = -1.60
DEG_LAT_TO_METERS = 111320
DEG_LNG_TO_METERS = 108740 
CELL_SIZE_METERS = 50

def latlng_to_grid(lat, lng):
    x = int((lng - LNG_MIN) * DEG_LNG_TO_METERS / CELL_SIZE_METERS)
    y = int((lat - LAT_MIN) * DEG_LAT_TO_METERS / CELL_SIZE_METERS)
    return x, y

def haversine_distance(lat1, lon1, lat2, lon2):
    """Méthode classique (Distance sphérique exacte pour la Terre)"""
    R = 6371000 # Rayon de la Terre en mètres
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2.0)**2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2.0)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def get_discrete_disk_cells(center_lat, center_lng, radius_meters):
    center_x, center_y = latlng_to_grid(center_lat, center_lng)
    r_cells = radius_meters / CELL_SIZE_METERS
    min_x = math.floor(center_x - r_cells)
    max_x = math.ceil(center_x + r_cells)
    min_y = math.floor(center_y - r_cells)
    max_y = math.ceil(center_y + r_cells)
    
    cells = []
    r_sq = r_cells ** 2
    for x in range(min_x, max_x + 1):
        for y in range(min_y, max_y + 1):
            if (x - center_x)**2 + (y - center_y)**2 <= r_sq:
                cells.append((x, y))
    return cells, center_x, center_y
