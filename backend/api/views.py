import json
import os
import time
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .discrete_geometry import get_discrete_disk_cells, haversine_distance, latlng_to_grid
from .discrete_geometry import CELL_SIZE_METERS, LAT_MIN, LNG_MIN, DEG_LAT_TO_METERS, DEG_LNG_TO_METERS

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_FILE = os.path.join(BASE_DIR, 'data', 'pharmacies.json')

with open(DATA_FILE, 'r', encoding='utf-8') as f:
    PHARMACIES_DATA = json.load(f)

# PRE-INDEXATION DISCRETE
# C'est ici que l'approche discrète prend son sens: on groupe les points par cellule de grille.
GRID_INDEX = {}
for p in PHARMACIES_DATA:
    x, y = latlng_to_grid(p['lat'], p['lng'])
    if (x, y) not in GRID_INDEX:
        GRID_INDEX[(x, y)] = []
    GRID_INDEX[(x, y)].append(p)

@csrf_exempt
def search_pharmacies(request):
    if request.method == 'GET':
        try:
            lat = float(request.GET.get('lat', 12.37))
            lng = float(request.GET.get('lng', -1.52))
            radius = float(request.GET.get('radius', 1000))
            
            # --- 1. METHODE CLASSIQUE (Distance Haversine sur tous les points, Complexité O(N)) ---
            start_classic = time.perf_counter()
            classic_results = []
            for p in PHARMACIES_DATA:
                if haversine_distance(lat, lng, p['lat'], p['lng']) <= radius:
                    classic_results.append(p)
            time_classic = (time.perf_counter() - start_classic) * 1000 # ms
            
            # --- 2. METHODE DISCRETE (Sur grille, Complexité indépendante de N, dépend du Rayon) ---
            start_discrete = time.perf_counter()
            valid_cells, cx, cy = get_discrete_disk_cells(lat, lng, radius)
            discrete_results = []
            for cell in valid_cells:
                if cell in GRID_INDEX:
                    discrete_results.extend(GRID_INDEX[cell])
            time_discrete = (time.perf_counter() - start_discrete) * 1000 # ms
            
            # Préparation des cellules pour affichage Leaflet
            grid_polygons = []
            for (x, y) in valid_cells:
                cell_lng = LNG_MIN + (x * CELL_SIZE_METERS) / DEG_LNG_TO_METERS
                cell_lat = LAT_MIN + (y * CELL_SIZE_METERS) / DEG_LAT_TO_METERS
                grid_polygons.append({'lat': cell_lat, 'lng': cell_lng})
                
            # Calcul de l'accélération
            speedup = round(time_classic / time_discrete, 1) if time_discrete > 0.001 else "∞"
                
            return JsonResponse({
                'status': 'success',
                'dataset_size': len(PHARMACIES_DATA),
                'metrics': {
                    'classic_time_ms': round(time_classic, 2),
                    'discrete_time_ms': round(time_discrete, 2),
                    'classic_count': len(classic_results),
                    'discrete_count': len(discrete_results),
                    'speedup_factor': speedup
                },
                'results': discrete_results[:100], # Seulement 100 pour ne pas surcharger le navigateur
                'grid_cells': grid_polygons,
                'cell_size_meters': CELL_SIZE_METERS
            })
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)
