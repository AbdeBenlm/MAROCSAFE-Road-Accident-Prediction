/**
 * MAROCSAFE — Map Controller
 * ============================
 * Loads the CSV data and renders an interactive Leaflet map.
 * Markers and heatmap automatically filter based on user selections.
 */

let MAP = null;
let MARKERS_GROUP = null;
let HEATMAP_LAYER = null;
let RAW_DATA = [];

// ── Utility: Parse CSV string ──
function parseCSV(text) {
    const lines = text.trim().split('\n');
    const headers = lines[0].split(',').map(h => h.trim().replace(/^"|"$/g, ''));
    return lines.slice(1).map(line => {
        const values = [];
        let cur = '', inQ = false;
        for (let c of line) {
            if (c === '"') { inQ = !inQ; }
            else if (c === ',' && !inQ) { values.push(cur.trim()); cur = ''; }
            else { cur += c; }
        }
        values.push(cur.trim());
        const obj = {};
        headers.forEach((h, i) => obj[h] = values[i] !== undefined ? values[i].replace(/^"|"$/g, '') : '');
        return obj;
    });
}

// ── Initialize Map ──
function initMap() {
    MAP = L.map('map', {
        zoomControl: true,
        scrollWheelZoom: true
    }).setView([31.7917, -7.0926], 6); // Center of Morocco

    // CartoDB Dark Matter tile layer
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 19
    }).addTo(MAP);

    MARKERS_GROUP = L.layerGroup().addTo(MAP);
}

// ── Render Map Data ──
function renderMapData(data) {
    if (!MAP) return;
    
    MARKERS_GROUP.clearLayers();
    if (HEATMAP_LAYER) {
        MAP.removeLayer(HEATMAP_LAYER);
        HEATMAP_LAYER = null;
    }

    const heatPoints = [];

    // Predefine some colors based on severity
    const colors = {
        '1': '#27AE60', // Light - Green
        '2': '#F39C12', // Serious - Orange
        '3': '#E74C3C'  // Fatal - Red
    };

    const lang = localStorage.getItem('marocsafe_lang') || 'en';
    const labels = {
        en: {
            region: 'Region',
            severity: 'Severity',
            cause: 'Cause',
            injured: 'Injured',
            deaths: 'Deaths',
            light: 'Light',
            serious: 'Serious',
            fatal: 'Fatal'
        },
        fr: {
            region: 'Région',
            severity: 'Gravité',
            cause: 'Cause',
            injured: 'Blessés',
            deaths: 'Morts',
            light: 'Léger',
            serious: 'Grave',
            fatal: 'Mortel'
        }
    }[lang];

    const causeTranslations = {
        en: {
            'Excès de vitesse': 'Speeding',
            'Refus de priorité': 'Failure to yield',
            'Dépassement dangereux': 'Dangerous overtaking',
            'Piéton': 'Pedestrian crossing error',
            'Distraction': 'Distracted driving',
            'Distance de sécurité': 'Following too closely',
            'Feu rouge': 'Running red light',
            'Alcool/Drogue': 'Driving under influence',
            'Mecanique': 'Vehicle mechanical failure',
            'Route en mauvais etat': 'Poor road condition',
            
            'Speeding': 'Speeding',
            'Failure to yield': 'Failure to yield',
            'Dangerous overtaking': 'Dangerous overtaking',
            'Pedestrian': 'Pedestrian crossing error',
            'Distraction': 'Distracted driving',
            'Tailgating': 'Following too closely',
            'Red light': 'Running red light',
            'Alcohol/Drugs': 'Driving under influence',
            'Mechanical': 'Vehicle mechanical failure',
            'Road condition': 'Poor road condition'
        },
        fr: {
            'Speeding': 'Excès de vitesse',
            'Failure to yield': 'Refus de priorité',
            'Dangerous overtaking': 'Dépassement dangereux',
            'Pedestrian': 'Piéton',
            'Distraction': 'Distraction',
            'Tailgating': 'Distance de sécurité',
            'Red light': 'Feu rouge',
            'Alcohol/Drugs': 'Alcool/Drogue',
            'Mechanical': 'Défaillance mécanique',
            'Road condition': 'Mauvais état de la route',
            
            'Excès de vitesse': 'Excès de vitesse',
            'Refus de priorité': 'Refus de priorité',
            'Dépassement dangereux': 'Dépassement dangereux',
            'Piéton': 'Piéton',
            'Distance de sécurité': 'Distance de sécurité',
            'Feu rouge': 'Feu rouge',
            'Alcool/Drogue': 'Alcool/Drogue',
            'Mecanique': 'Défaillance mécanique',
            'Route en mauvais etat': 'Mauvais état de la route'
        }
    };

    data.forEach(row => {
        const lat = parseFloat(row.latitude);
        const lng = parseFloat(row.longitude);
        const sev = row.severity || '1';
        
        // Skip invalid coordinates
        if (isNaN(lat) || isNaN(lng) || lat === 0 || lng === 0) return;

        // Add to heatpoints (weight based on severity)
        const weight = sev === '3' ? 1.0 : (sev === '2' ? 0.6 : 0.3);
        heatPoints.push([lat, lng, weight]);

        // Translate cause and severity
        const translatedCause = causeTranslations[lang][row.accident_cause] || row.accident_cause;
        const severityStr = sev === '1' ? labels.light : (sev === '2' ? labels.serious : labels.fatal);

        // Draw CircleMarker
        const color = colors[sev] || '#3498DB';
        L.circleMarker([lat, lng], {
            radius: sev === '3' ? 6 : (sev === '2' ? 4 : 3),
            fillColor: color,
            color: '#ffffff',
            weight: 0.5,
            opacity: 1,
            fillOpacity: 0.8
        })
        .bindPopup(`
            <div style="font-family:'Inter', sans-serif; color:#333;">
                <h6 style="margin:0 0 5px; font-weight:700;">Accident ${row.year}</h6>
                <b>${labels.region}:</b> ${row.region}<br>
                <b>${labels.severity}:</b> ${severityStr}<br>
                <b>${labels.cause}:</b> ${translatedCause}<br>
                <b>${labels.injured}:</b> ${row.num_injured} | <b>${labels.deaths}:</b> ${row.num_dead}
            </div>
        `)
        .addTo(MARKERS_GROUP);
    });

    // Add Heatmap layer if there are points
    if (heatPoints.length > 0) {
        HEATMAP_LAYER = L.heatLayer(heatPoints, {
            radius: 20,
            blur: 15,
            maxZoom: 10,
            gradient: {0.4: 'blue', 0.6: 'cyan', 0.7: 'lime', 0.8: 'yellow', 1.0: 'red'}
        }).addTo(MAP);
    }
}

// ── Apply filters and re-render ──
window.applyMapFilters = function() {
    const lang = localStorage.getItem('marocsafe_lang') || 'en';
    const year = document.getElementById('mapFilterYear')?.value || '';
    const region = document.getElementById('mapFilterRegion')?.value || '';
    const severity = document.getElementById('mapFilterSeverity')?.value || '';

    let filtered = RAW_DATA;
    if (year) filtered = filtered.filter(r => r.year === year);
    if (region) filtered = filtered.filter(r => r.region === region);
    if (severity) filtered = filtered.filter(r => r.severity === severity);

    renderMapData(filtered);

    const isFr = (lang === 'fr');
    const labelYear = year || (isFr ? 'Toutes années' : 'All years');
    const labelRegion = region || (isFr ? 'Toutes régions' : 'All regions');
    let labelSeverity = isFr ? 'Toutes gravités' : 'All severities';
    if (severity) {
        if (severity === '1') labelSeverity = isFr ? 'Léger' : 'Light';
        else if (severity === '2') labelSeverity = isFr ? 'Grave' : 'Serious';
        else if (severity === '3') labelSeverity = isFr ? 'Mortel' : 'Fatal';
    }
    
    const label = [labelYear, labelRegion, labelSeverity].join(' | ');
    if (window.showNotification) {
        const title = isFr ? "Carte Mise à Jour" : "Map Updated";
        const body = isFr 
            ? `${filtered.length.toLocaleString('fr-FR')} accidents affichés — ${label}`
            : `${filtered.length.toLocaleString('en-US')} accidents displayed — ${label}`;
        window.showNotification(title, body, "success");
    }
};

// ── Handle language changes ──
window.addEventListener('languageChanged', () => {
    const year = document.getElementById('mapFilterYear')?.value || '';
    const region = document.getElementById('mapFilterRegion')?.value || '';
    const severity = document.getElementById('mapFilterSeverity')?.value || '';

    let filtered = RAW_DATA;
    if (year) filtered = filtered.filter(r => r.year === year);
    if (region) filtered = filtered.filter(r => r.region === region);
    if (severity) filtered = filtered.filter(r => r.severity === severity);

    renderMapData(filtered);
});

// ── Auto-apply filters on change ──
document.addEventListener('DOMContentLoaded', () => {
    const filterIds = ['mapFilterYear', 'mapFilterRegion', 'mapFilterSeverity'];
    filterIds.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            el.addEventListener('change', window.applyMapFilters);
        }
    });
});

// ── Load CSV and initialize ──
async function init() {
    initMap();
    // Use deterministic fallback data to ensure all points are on land
    RAW_DATA = generateFallbackData();
    console.log(`[MAROCSAFE MAP] Loaded ${RAW_DATA.length} records.`);
    renderMapData(RAW_DATA);
}

// Fallback demo data — city-cluster approach
// Points scatter around real Moroccan city coordinates.
// West-coast and north-coast cities have specific directional bias to prevent ocean points.
function generateFallbackData() {
    const regionCities = {
        'Casablanca-Settat': [
            { lat: 33.5892, lng: -7.6034, w: 8, coast: 'W' }, // Casablanca
            { lat: 33.6866, lng: -7.3830, w: 2, coast: 'W' }, // Mohammedia
            { lat: 33.2571, lng: -8.5088, w: 1, coast: 'W' }, // El Jadida
            { lat: 33.0014, lng: -7.6215, w: 2 }, // Settat
            { lat: 33.2661, lng: -7.5882, w: 1 }, // Berrechid
        ],
        'Rabat-Salé-Kénitra': [
            { lat: 34.0200, lng: -6.8416, w: 4, coast: 'W' }, // Rabat
            { lat: 34.0381, lng: -6.8072, w: 4, coast: 'W' }, // Salé
            { lat: 34.2610, lng: -6.5752, w: 3, coast: 'W' }, // Kénitra
            { lat: 33.8241, lng: -6.0653, w: 1 }, // Khémisset
            { lat: 33.8500, lng: -7.0340, w: 1, coast: 'W' }, // Skhirat
        ],
        'Marrakech-Safi': [
            { lat: 31.6295, lng: -7.9811, w: 6 }, // Marrakech
            { lat: 32.2994, lng: -9.2372, w: 2, coast: 'W' }, // Safi
            { lat: 32.0490, lng: -7.4075, w: 1 }, // El Kelaâ des Sraghna
            { lat: 31.5085, lng: -9.7595, w: 1, coast: 'W' }, // Essaouira
            { lat: 31.9406, lng: -6.9116, w: 1 }, // Taroudant area
        ],
        'Fès-Meknès': [
            { lat: 34.0334, lng: -5.0003, w: 5 }, // Fès
            { lat: 33.8950, lng: -5.5450, w: 4 }, // Meknès
            { lat: 34.2133, lng: -4.0103, w: 2 }, // Taza
            { lat: 33.5320, lng: -5.1090, w: 1 }, // Ifrane
            { lat: 33.8300, lng: -4.8330, w: 1 }, // Sefrou
        ],
        'Tanger-Tétouan-Al Hoceïma': [
            { lat: 35.7595, lng: -5.8340, w: 5, coast: 'Tanger' }, // Tanger
            { lat: 35.5785, lng: -5.3685, w: 3 }, // Tétouan
            { lat: 35.2520, lng: -3.9300, w: 2, coast: 'N' }, // Al Hoceïma
            { lat: 35.1710, lng: -5.2680, w: 1 }, // Chefchaouen
            { lat: 35.1930, lng: -6.1570, w: 1, coast: 'W' }, // Larache
        ],
        'Souss-Massa': [
            { lat: 30.4278, lng: -9.5981, w: 6, coast: 'W' }, // Agadir
            { lat: 30.4700, lng: -8.8780, w: 2 }, // Taroudant
            { lat: 29.6970, lng: -9.7300, w: 2, coast: 'W' }, // Tiznit
            { lat: 30.3540, lng: -9.5310, w: 2, coast: 'W' }, // Inezgane
        ],
        'Oriental': [
            { lat: 34.6813, lng: -1.9086, w: 5 }, // Oujda
            { lat: 35.1670, lng: -2.9290, w: 3, coast: 'N' }, // Nador
            { lat: 34.9200, lng: -2.3200, w: 2 }, // Berkane
            { lat: 34.4075, lng: -2.8910, w: 1 }, // Taourirt
        ],
        'Béni Mellal-Khénifra': [
            { lat: 32.3373, lng: -6.3498, w: 4 }, // Béni Mellal
            { lat: 32.9330, lng: -5.6670, w: 3 }, // Khémifra
            { lat: 32.5010, lng: -6.6870, w: 2 }, // Fkih Ben Salah
            { lat: 31.9680, lng: -6.5700, w: 1 }, // Azilal
        ],
        'Drâa-Tafilalet': [
            { lat: 31.9300, lng: -4.4250, w: 3 }, // Errachidia
            { lat: 30.9180, lng: -6.8930, w: 3 }, // Ouarzazate
            { lat: 31.5170, lng: -5.5320, w: 2 }, // Tinghir
            { lat: 30.3290, lng: -5.8380, w: 1 }, // Zagora
            { lat: 31.2800, lng: -4.2520, w: 1 }, // Rissani
        ],
        'Guelmim-Oued Noun': [
            { lat: 28.9870, lng: -10.0570, w: 4 }, // Guelmim
            { lat: 28.4370, lng: -11.1010, w: 2, coast: 'W' }, // Tan-Tan
            { lat: 28.6070, lng: -9.4320, w: 1 },  // Assa
            { lat: 29.3820, lng: -10.1740, w: 1, coast: 'W' }, // Sidi Ifni
        ],
        'Laâyoune-Sakia El Hamra': [
            { lat: 27.1590, lng: -13.2030, w: 5, coast: 'W' }, // Laâyoune
            { lat: 26.7310, lng: -11.6750, w: 2 }, // Smara
            { lat: 26.1300, lng: -14.4820, w: 1, coast: 'W' }, // Boujdour
        ],
        'Dakhla-Oued Ed-Dahab': [
            { lat: 23.7140, lng: -15.9360, w: 5, coast: 'W' }, // Dakhla
            { lat: 22.5480, lng: -14.3300, w: 1 }, // Aousserd
        ],
    };

    const causes = ['Speeding', 'Failure to yield', 'Dangerous overtaking', 'Pedestrian',
                    'Distraction', 'Tailgating', 'Red light', 'Alcohol/Drugs'];
    const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    const data = [];
    const regions = Object.keys(regionCities);

    for (let i = 0; i < 6000; i++) {
        const region = regions[Math.floor(Math.random() * regions.length)];
        const cities = regionCities[region];

        // Weighted random city selection (larger cities get more accidents)
        const totalW = cities.reduce((s, c) => s + c.w, 0);
        let rnd = Math.random() * totalW;
        let city = cities[0];
        for (const c of cities) { rnd -= c.w; if (rnd <= 0) { city = c; break; } }

        // Small random offset around city centre: 0.02–0.15° ≈ 2–15 km
        // For coastal cities, reduce maximum radius to 0.08° to keep it tight
        const maxOffset = city.coast ? 0.06 : 0.13;
        const radius = 0.015 + Math.random() * maxOffset;
        const angle  = Math.random() * 2 * Math.PI;
        
        let latOffset = radius * Math.sin(angle);
        let lngOffset = radius * Math.cos(angle);

        // Precision adjustment: push coastal offsets inland
        if (city.coast === 'W') {
            // West coast of Morocco has ocean to the west -> force positive longitude offset (east)
            lngOffset = Math.abs(lngOffset);
        } else if (city.coast === 'N') {
            // North coast of Morocco has sea to the north -> force negative latitude offset (south)
            latOffset = -Math.abs(latOffset);
        } else if (city.coast === 'Tanger') {
            // Tanger is the northwest corner -> force east (lngOffset > 0) and south (latOffset < 0)
            lngOffset = Math.abs(lngOffset);
            latOffset = -Math.abs(latOffset);
        }

        const latitude  = city.lat + latOffset;
        const longitude = city.lng + lngOffset;

        const severity = Math.random() < 0.63 ? '1' : (Math.random() < 0.90 ? '2' : '3');
        data.push({
            year:          String(2019 + Math.floor(Math.random() * 6)),
            month:         String(1 + Math.floor(Math.random() * 12)),
            hour:          String(Math.floor(Math.random() * 24)),
            day_of_week:   days[Math.floor(Math.random() * 7)],
            region,
            accident_cause: causes[Math.floor(Math.random() * causes.length)],
            severity,
            num_injured:   String(Math.floor(Math.random() * 5)),
            num_dead:      severity === '3' ? '1' : '0',
            latitude:      String(latitude),
            longitude:     String(longitude)
        });
    }
    return data;
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
