// Initialisation de la carte sur Ouagadougou
const map = L.map('map').setView([12.3714, -1.5197], 13);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '© OpenStreetMap contributors'
}).addTo(map);

let currentCircle = null;
let currentGrid = null;
let pharmacyMarkers = L.layerGroup().addTo(map);

map.on('click', function(e) {
    const lat = e.latlng.lat;
    const lng = e.latlng.lng;
    const radius = document.getElementById('radius').value;
    
    searchPharmacies(lat, lng, radius);
});

async function searchPharmacies(lat, lng, radius) {
    try {
        const response = await fetch(`http://127.0.0.1:8000/api/search/?lat=${lat}&lng=${lng}&radius=${radius}`);
        const data = await response.json();
        
        if (data.status === 'success') {
            displayResults(data, lat, lng, radius);
        } else {
            console.error(data.message);
            alert("Erreur lors de la recherche: " + data.message);
        }
    } catch (error) {
        console.error("Erreur de connexion", error);
        alert("Impossible de contacter le serveur. Le serveur Django est-il lancé sur le port 8000 ?");
    }
}

function displayResults(data, centerLat, centerLng, radius) {
    // Nettoyage de la carte
    if (currentCircle) map.removeLayer(currentCircle);
    if (currentGrid) map.removeLayer(currentGrid);
    pharmacyMarkers.clearLayers();
    
    // 1. Dessiner le cercle théorique euclidien (pour comparaison)
    currentCircle = L.circle([centerLat, centerLng], {
        color: 'red',
        fillColor: 'transparent',
        weight: 2,
        dashArray: '5, 5',
        radius: parseInt(radius)
    }).addTo(map);
    
    // 2. Dessiner la grille du Cercle Discret Analytique
    // Les cellules sont renvoyées par le backend (leur centre)
    const cellSize = data.cell_size_meters;
    const cellSizeLat = cellSize / 111320;
    const cellSizeLng = cellSize / 108740;
    
    const gridPolygons = data.grid_cells.map(cell => {
        const bounds = [
            [cell.lat - cellSizeLat/2, cell.lng - cellSizeLng/2], // Sud Ouest
            [cell.lat + cellSizeLat/2, cell.lng + cellSizeLng/2]  // Nord Est
        ];
        return L.rectangle(bounds);
    });
    
    currentGrid = L.featureGroup(gridPolygons).setStyle({
        color: '#3498db',
        weight: 1,
        fillColor: '#3498db',
        fillOpacity: 0.3
    }).addTo(map);
    
    // 3. Mettre à jour le panneau de performance
    document.getElementById('total-db-size').textContent = data.dataset_size.toLocaleString();
    document.getElementById('time-classic').textContent = data.metrics.classic_time_ms + ' ms';
    document.getElementById('count-classic').textContent = data.metrics.classic_count;
    
    document.getElementById('time-discrete').textContent = data.metrics.discrete_time_ms + ' ms';
    document.getElementById('count-discrete').textContent = data.metrics.discrete_count;
    
    document.getElementById('speedup-factor').textContent = data.metrics.speedup_factor + 'x';
    
    // 4. Placer les pharmacies trouvées (limitées à 100)
    const ul = document.getElementById('pharmacy-list');
    ul.innerHTML = '';
    
    data.results.forEach(p => {
        L.marker([p.lat, p.lng])
            .bindPopup(`<b>${p.name}</b>`)
            .addTo(pharmacyMarkers);
            
        const li = document.createElement('li');
        li.innerHTML = `<strong>${p.name}</strong>Lat: ${p.lat.toFixed(4)}, Lng: ${p.lng.toFixed(4)}`;
        ul.appendChild(li);
    });
}
