import json
import random
import os

# Ouagadougou bounding box approx
LAT_MIN = 12.30
LAT_MAX = 12.45
LNG_MIN = -1.60
LNG_MAX = -1.45

PHARMACY_NAMES = [
    "Pharmacie Kadiogo", "Pharmacie du Grand Marché", "Pharmacie de la Paix",
    "Pharmacie Nouvelle", "Pharmacie du Progrès", "Pharmacie Wend-Kuuni",
    "Pharmacie Yennenga", "Pharmacie de l'Aéroport", "Pharmacie 2000",
    "Pharmacie Les Flamboyants"
]

def generate_mock_data(num_pharmacies=25000):
    pharmacies = []
    for i in range(num_pharmacies):
        lat = random.uniform(LAT_MIN, LAT_MAX)
        lng = random.uniform(LNG_MIN, LNG_MAX)
        name = random.choice(PHARMACY_NAMES) + f" #{i+1}"
        
        pharmacies.append({
            "id": i + 1,
            "name": name,
            "lat": lat,
            "lng": lng
        })
    
    os.makedirs('data', exist_ok=True)
    with open('data/pharmacies.json', 'w', encoding='utf-8') as f:
        json.dump(pharmacies, f, ensure_ascii=False) # No indent to save space
        
    print(f"Generated {num_pharmacies} pharmacies in data/pharmacies.json")

if __name__ == "__main__":
    generate_mock_data()
