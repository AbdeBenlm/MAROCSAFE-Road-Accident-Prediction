/**
 * MAROCSAFE — Dynamic Dashboard Charts
 * =========================================
 * Loads the real CSV dataset and renders/updates all charts
 * based on user filter selections (year, region, severity).
 */

// ── Dark theme defaults ──
Chart.defaults.color = '#A0B4C8';
Chart.defaults.borderColor = 'rgba(255,255,255,0.06)';
Chart.defaults.font.family = "'Inter', sans-serif";

const CHART_COLORS = {
    primary: '#2980B9', secondary: '#C0392B', accent: '#3498DB',
    success: '#27AE60', warning: '#F39C12', danger: '#E74C3C',
    purple: '#8E44AD', teal: '#1ABC9C',
};
const GRADIENT_COLORS = [
    '#2980B9','#3498DB','#1ABC9C','#27AE60','#F39C12','#E67E22','#E74C3C','#C0392B','#8E44AD','#1A5276'
];

// ── Global state ──
let RAW_DATA = [];
let CHART_INSTANCES = {};

function getCurrentLang() {
    return localStorage.getItem('marocsafe_lang') || 'en';
}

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

// ── Utility: Count by field ──
function countBy(data, field) {
    const counts = {};
    data.forEach(r => {
        const v = r[field];
        counts[v] = (counts[v] || 0) + 1;
    });
    return counts;
}

// ── Utility: Sum by field ──
function sumBy(data, field) {
    return data.reduce((s, r) => s + (parseFloat(r[field]) || 0), 0);
}

// ── Destroy and recreate chart ──
function makeChart(id, config) {
    if (CHART_INSTANCES[id]) {
        CHART_INSTANCES[id].destroy();
    }
    const ctx = document.getElementById(id);
    if (!ctx) return;
    CHART_INSTANCES[id] = new Chart(ctx, config);
}

// ── Chart 1: Accidents by Hour ──
function renderHourly(data) {
    const hourCounts = Array(24).fill(0);
    data.forEach(r => {
        const h = parseInt(r.hour);
        if (!isNaN(h) && h >= 0 && h < 24) hourCounts[h]++;
    });
    const max = Math.max(...hourCounts);
    makeChart('chartHourly', {
        type: 'bar',
        data: {
            labels: Array.from({length: 24}, (_, i) => `${i}:00`),
            datasets: [{
                label: 'Accidents',
                data: hourCounts,
                backgroundColor: hourCounts.map(v => {
                    const r = v / max;
                    if (r > 0.7) return CHART_COLORS.danger;
                    if (r > 0.4) return CHART_COLORS.warning;
                    return CHART_COLORS.primary;
                }),
                borderRadius: 4, borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false }, tooltip: { backgroundColor: '#1B2A4A', borderColor: '#2980B9', borderWidth: 1 } },
            scales: { y: { grid: { color: 'rgba(255,255,255,0.04)' } }, x: { grid: { display: false } } }
        }
    });
}

// ── Chart 2: Accidents by Day ──
function renderDaily(data) {
    const lang = getCurrentLang();
    const dayOrder = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
    const dayLabels = lang === 'fr' 
        ? ['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche']
        : ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
    const counts = countBy(data, 'day_of_week');
    const values = dayOrder.map(d => counts[d] || 0);
    makeChart('chartDaily', {
        type: 'bar',
        data: {
            labels: dayLabels,
            datasets: [{
                label: lang === 'fr' ? 'Accidents' : 'Accidents',
                data: values,
                backgroundColor: values.map((_, i) =>
                    i >= 5 ? CHART_COLORS.danger : (i === 4 ? CHART_COLORS.warning : CHART_COLORS.primary)
                ),
                borderRadius: 6, borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { grid: { color: 'rgba(255,255,255,0.04)' } }, x: { grid: { display: false } } }
        }
    });
}

// ── Chart 3: Monthly Trend ──
function renderMonthly(data) {
    const lang = getCurrentLang();
    const monthLabels = lang === 'fr' 
        ? ['Jan','Fév','Mar','Avr','Mai','Jun','Jul','Aoû','Sep','Oct','Nov','Déc']
        : ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    const counts = Array(12).fill(0);
    data.forEach(r => {
        const m = parseInt(r.month);
        if (!isNaN(m) && m >= 1 && m <= 12) counts[m - 1]++;
    });
    makeChart('chartMonthly', {
        type: 'line',
        data: {
            labels: monthLabels,
            datasets: [{
                label: 'Accidents',
                data: counts,
                borderColor: CHART_COLORS.danger,
                backgroundColor: 'rgba(231,76,60,0.1)',
                fill: true, tension: 0.4,
                pointRadius: 5, pointBackgroundColor: CHART_COLORS.warning,
                pointBorderColor: CHART_COLORS.danger, pointBorderWidth: 2, borderWidth: 3,
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { grid: { color: 'rgba(255,255,255,0.04)' } }, x: { grid: { display: false } } }
        }
    });
}

// ── Chart 4: Severity Distribution ──
function renderSeverity(data) {
    const lang = getCurrentLang();
    let light = 0, serious = 0, fatal = 0;
    data.forEach(r => {
        const s = parseInt(r.severity);
        if (s === 1) light++;
        else if (s === 2) serious++;
        else if (s === 3) fatal++;
    });
    makeChart('chartSeverity', {
        type: 'doughnut',
        data: {
            labels: lang === 'fr' ? ['Léger', 'Grave', 'Mortel'] : ['Light', 'Serious', 'Fatal'],
            datasets: [{
                data: [light, serious, fatal],
                backgroundColor: [CHART_COLORS.success, CHART_COLORS.warning, CHART_COLORS.danger],
                borderColor: '#1B2A4A', borderWidth: 3, hoverOffset: 10,
            }]
        },
        options: {
            responsive: true, cutout: '60%',
            plugins: { legend: { position: 'bottom', labels: { padding: 20, usePointStyle: true, pointStyle: 'circle' } } }
        }
    });
}

// ── Chart 5: Accidents by Region ──
function renderRegion(data) {
    const counts = countBy(data, 'region');
    const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]);
    const labels = sorted.map(e => e[0]);
    const values = sorted.map(e => e[1]);
    makeChart('chartRegion', {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Accidents',
                data: values,
                backgroundColor: values.map((_, i) => GRADIENT_COLORS[i % GRADIENT_COLORS.length]),
                borderRadius: 4, borderSkipped: false,
            }]
        },
        options: {
            indexAxis: 'y', responsive: true,
            plugins: { legend: { display: false } },
            scales: { x: { grid: { color: 'rgba(255,255,255,0.04)' } }, y: { grid: { display: false } } }
        }
    });
}

// ── Chart 6: Weather vs Accidents ──
function renderWeather(data) {
    const lang = getCurrentLang();
    const weatherTranslations = {
        'Clear': { en: 'Clear', fr: 'Dégagé' },
        'Cloudy': { en: 'Cloudy', fr: 'Nuageux' },
        'Light rain': { en: 'Light rain', fr: 'Pluie légère' },
        'Heavy rain': { en: 'Heavy rain', fr: 'Forte pluie' },
        'Fog': { en: 'Fog', fr: 'Brouillard' },
        'Windy': { en: 'Windy', fr: 'Venteux' },
        'Rain': { en: 'Rain', fr: 'Pluie' },
        'Sandstorm': { en: 'Sandstorm', fr: 'Tempête de sable' },
        'Unknown': { en: 'Unknown', fr: 'Inconnu' }
    };
    
    const weatherMap = {};
    data.forEach(r => {
        const w = r.weather_condition || 'Unknown';
        const s = parseInt(r.severity);
        if (!weatherMap[w]) weatherMap[w] = [0, 0, 0];
        if (s === 1) weatherMap[w][0]++;
        else if (s === 2) weatherMap[w][1]++;
        else if (s === 3) weatherMap[w][2]++;
    });
    
    const rawLabels = Object.keys(weatherMap);
    const labels = rawLabels.map(w => {
        const entry = weatherTranslations[w];
        return entry ? entry[lang] : w;
    });
    
    makeChart('chartWeather', {
        type: 'bar',
        data: {
            labels,
            datasets: [
                { label: lang === 'fr' ? 'Léger' : 'Light', data: rawLabels.map(l => weatherMap[l][0]), backgroundColor: CHART_COLORS.success, borderRadius: 3 },
                { label: lang === 'fr' ? 'Grave' : 'Serious', data: rawLabels.map(l => weatherMap[l][1]), backgroundColor: CHART_COLORS.warning, borderRadius: 3 },
                { label: lang === 'fr' ? 'Mortel' : 'Fatal', data: rawLabels.map(l => weatherMap[l][2]), backgroundColor: CHART_COLORS.danger, borderRadius: 3 },
            ]
        },
        options: {
            responsive: true,
            plugins: { legend: { position: 'top', labels: { usePointStyle: true, pointStyle: 'circle', padding: 15 } } },
            scales: { y: { grid: { color: 'rgba(255,255,255,0.04)' } }, x: { grid: { display: false } } }
        }
    });
}

// ── Chart 7: Accident Causes ──
function renderCauses(data) {
    const lang = getCurrentLang();
    const causeTranslations = {
        'Excès de vitesse': { en: 'Speeding', fr: 'Excès de vitesse' },
        'Refus de priorité': { en: 'Failure to yield', fr: 'Refus de priorité' },
        'Dépassement dangereux': { en: 'Dangerous overtaking', fr: 'Dépassement dangereux' },
        'Piéton': { en: 'Pedestrian crossing error', fr: 'Piéton' },
        'Distraction': { en: 'Distracted driving', fr: 'Distraction' },
        'Distance de sécurité': { en: 'Following too closely', fr: 'Distance de sécurité' },
        'Feu rouge': { en: 'Running red light', fr: 'Feu rouge' },
        'Alcool/Drogue': { en: 'Driving under influence', fr: 'Alcool/Drogue' },
        'Mecanique': { en: 'Vehicle mechanical failure', fr: 'Défaillance mécanique' },
        'Route en mauvais etat': { en: 'Poor road condition', fr: 'Mauvais état de la route' },
        
        'Speeding': { en: 'Speeding', fr: 'Excès de vitesse' },
        'Failure to yield': { en: 'Failure to yield', fr: 'Refus de priorité' },
        'Dangerous overtaking': { en: 'Dangerous overtaking', fr: 'Dépassement dangereux' },
        'Pedestrian': { en: 'Pedestrian crossing error', fr: 'Piéton' },
        'Tailgating': { en: 'Following too closely', fr: 'Distance de sécurité' },
        'Red light': { en: 'Running red light', fr: 'Feu rouge' },
        'Alcohol/Drugs': { en: 'Driving under influence', fr: 'Alcool/Drogue' },
        'Mechanical': { en: 'Vehicle mechanical failure', fr: 'Défaillance mécanique' },
        'Road condition': { en: 'Poor road condition', fr: 'Mauvais état de la route' }
    };
    
    const counts = countBy(data, 'accident_cause');
    const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]).slice(0, 10);
    const rawLabels = sorted.map(e => e[0]);
    const values = sorted.map(e => e[1]);
    
    const labels = rawLabels.map(c => {
        const entry = causeTranslations[c];
        return entry ? entry[lang] : c;
    });
    
    makeChart('chartCauses', {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: lang === 'fr' ? 'Accidents' : 'Accidents',
                data: values,
                backgroundColor: values.map((v, i) => {
                    const r = v / (values[0] || 1);
                    if (r > 0.6) return CHART_COLORS.danger;
                    if (r > 0.3) return CHART_COLORS.warning;
                    return CHART_COLORS.primary;
                }),
                borderRadius: 4, borderSkipped: false,
            }]
        },
        options: {
            indexAxis: 'y', responsive: true,
            plugins: { legend: { display: false } },
            scales: { x: { grid: { color: 'rgba(255,255,255,0.04)' } }, y: { grid: { display: false } } }
        }
    });
}

// ── Chart 8: Yearly Trend ──
function renderYearly(data) {
    const lang = getCurrentLang();
    const yearMap = {};
    data.forEach(r => {
        const y = r.year;
        if (!yearMap[y]) yearMap[y] = { total: 0, fatal: 0 };
        yearMap[y].total++;
        if (parseInt(r.severity) === 3) yearMap[y].fatal++;
    });
    const years = Object.keys(yearMap).sort();
    makeChart('chartYearly', {
        type: 'line',
        data: {
            labels: years,
            datasets: [
                {
                    label: 'Total',
                    data: years.map(y => yearMap[y].total),
                    borderColor: CHART_COLORS.primary, backgroundColor: 'rgba(41,128,185,0.1)',
                    fill: true, tension: 0.4, borderWidth: 3, pointRadius: 5,
                },
                {
                    label: lang === 'fr' ? 'Mortel' : 'Fatal',
                    data: years.map(y => yearMap[y].fatal),
                    borderColor: CHART_COLORS.danger, backgroundColor: 'rgba(231,76,60,0.1)',
                    fill: true, tension: 0.4, borderWidth: 2, pointRadius: 4,
                }
            ]
        },
        options: {
            responsive: true,
            plugins: { legend: { position: 'top', labels: { usePointStyle: true, pointStyle: 'circle', padding: 15 } } },
            scales: { y: { grid: { color: 'rgba(255,255,255,0.04)' } }, x: { grid: { display: false } } }
        }
    });
}

// ── Update KPI cards ──
function updateKPIs(data) {
    const lang = getCurrentLang();
    const total = data.length;
    const injured = sumBy(data, 'num_injured');
    const dead = sumBy(data, 'num_dead');

    const numLocale = (lang === 'fr' ? 'fr-FR' : 'en-US');
    const kpis = document.querySelectorAll('.kpi-value');
    if (kpis[0]) kpis[0].textContent = total.toLocaleString(numLocale);
    if (kpis[1]) kpis[1].textContent = Math.round(injured).toLocaleString(numLocale);
    if (kpis[2]) kpis[2].textContent = Math.round(dead).toLocaleString(numLocale);
    // ML precision stays constant
}

// ── Render ALL charts from filtered data ──
function renderAll(data) {
    updateKPIs(data);
    renderHourly(data);
    renderDaily(data);
    renderMonthly(data);
    renderSeverity(data);
    renderRegion(data);
    renderWeather(data);
    renderCauses(data);
    renderYearly(data);
}

// ── Apply filters and re-render ──
window.applyFilters = function() {
    const year = document.getElementById('filterYear')?.value || '';
    const region = document.getElementById('filterRegion')?.value || '';
    const severity = document.getElementById('filterSeverity')?.value || '';

    let filtered = RAW_DATA;
    if (year) filtered = filtered.filter(r => r.year === year);
    if (region) filtered = filtered.filter(r => r.region === region);
    if (severity) filtered = filtered.filter(r => r.severity === severity);

    if (filtered.length === 0) {
        if (window.showNotification) window.showNotification("No results", "No data matches these filters.", "danger");
        return;
    }

    renderAll(filtered);

    const label = [year || 'All years', region || 'All regions', severity ? (['','Light','Serious','Fatal'][parseInt(severity)]) : 'All severities'].join(' | ');
    if (window.showNotification) window.showNotification("Filters applied", `${filtered.length.toLocaleString('en-US')} accidents — ${label}`, "success");

    // Show filter badge
    let badge = document.getElementById('filterBadge');
    if (!badge) {
        badge = document.createElement('div');
        badge.id = 'filterBadge';
        badge.style.cssText = 'display:inline-flex;align-items:center;gap:8px;background:rgba(41,128,185,0.2);border:1px solid #2980B9;border-radius:8px;padding:4px 12px;font-size:0.8rem;margin-left:8px;';
        const filterBar = document.querySelector('.filter-bar');
        if (filterBar) filterBar.appendChild(badge);
    }
    badge.innerHTML = `<i class="bi bi-funnel-fill" style="color:#2980B9"></i> ${filtered.length.toLocaleString('en-US')} accidents <button onclick="resetFilters()" style="background:none;border:none;color:#E74C3C;cursor:pointer;font-size:1rem;padding:0 4px;" title="Reset">✕</button>`;
};

// ── Reset filters ──
window.resetFilters = function() {
    document.getElementById('filterYear').value = '';
    document.getElementById('filterRegion').value = '';
    document.getElementById('filterSeverity').value = '';
    const badge = document.getElementById('filterBadge');
    if (badge) badge.remove();
    renderAll(RAW_DATA);
    if (window.showNotification) window.showNotification("Filters reset", `${RAW_DATA.length.toLocaleString('en-US')} accidents displayed`, "info");
};

// ── Load CSV and initialize ──
async function init() {
    try {
        // Try to load the real processed CSV
        const resp = await fetch('data/accidents_morocco_processed.csv');
        if (!resp.ok) throw new Error('CSV not found');
        const text = await resp.text();
        RAW_DATA = parseCSV(text);
        console.log(`[MAROCSAFE] Loaded ${RAW_DATA.length} records from CSV`);
        renderAll(RAW_DATA);
    } catch (e) {
        console.warn('[MAROCSAFE] Could not load CSV, using embedded data:', e.message);
        // Fallback: embedded minimal data for demo
        RAW_DATA = generateFallbackData();
        renderAll(RAW_DATA);
    }
}

// ── Fallback demo data ──
function generateFallbackData() {
    const regions = ['Casablanca-Settat','Rabat-Salé-Kénitra','Marrakech-Safi','Fès-Meknès','Tanger-Tétouan-Al Hoceima','Souss-Massa','Oriental','Béni Mellal-Khénifra','Drâa-Tafilalet'];
    const causes = ['Excès de vitesse','Refus de priorité','Dépassement dangereux','Piéton','Distraction','Distance de sécurité','Feu rouge','Alcool/Drogue'];
    const weathers = ['Clear','Cloudy','Light rain','Heavy rain','Fog','Windy'];
    const days = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
    const data = [];
    for (let i = 0; i < 14932; i++) {
        const severity = Math.random() < 0.63 ? '1' : (Math.random() < 0.73 ? '2' : '3');
        data.push({
            year: String(2019 + Math.floor(Math.random() * 6)),
            month: String(1 + Math.floor(Math.random() * 12)),
            hour: String(Math.floor(Math.random() * 24)),
            day_of_week: days[Math.floor(Math.random() * 7)],
            region: regions[Math.floor(Math.random() * regions.length)],
            accident_cause: causes[Math.floor(Math.random() * causes.length)],
            weather_condition: weathers[Math.floor(Math.random() * weathers.length)],
            severity,
            num_injured: String(Math.floor(Math.random() * 5)),
            num_dead: severity === '3' ? '1' : '0',
        });
    }
    return data;
}

// ── Boot ──
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}

// ── Auto-apply filters on change ──
document.addEventListener('DOMContentLoaded', () => {
    const filterIds = ['filterYear', 'filterRegion', 'filterSeverity'];
    filterIds.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            el.addEventListener('change', window.applyFilters);
        }
    });
});

// ── Handle language changes ──
window.addEventListener('languageChanged', () => {
    const year = document.getElementById('filterYear')?.value || '';
    const region = document.getElementById('filterRegion')?.value || '';
    const severity = document.getElementById('filterSeverity')?.value || '';

    let filtered = RAW_DATA;
    if (year) filtered = filtered.filter(r => r.year === year);
    if (region) filtered = filtered.filter(r => r.region === region);
    if (severity) filtered = filtered.filter(r => r.severity === severity);

    renderAll(filtered);
});
