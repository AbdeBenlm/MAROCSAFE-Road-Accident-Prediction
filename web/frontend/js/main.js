/**
 * MAROCSAFE — Main JavaScript Module
 * ====================================
 * Handles: loading spinner, language toggle, animations, and shared utilities.
 */

// ════════════════════════════════════════════
// LOADING SPINNER
// ════════════════════════════════════════════
document.addEventListener('DOMContentLoaded', () => {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        setTimeout(() => {
            spinner.classList.add('hidden');
            setTimeout(() => spinner.remove(), 500);
        }, 800);
    }
    initLanguageToggle();
    initAnimations();
    initNumberCounters();
    
    // Auto translate iframes when they load
    document.querySelectorAll('iframe').forEach(iframe => {
        iframe.addEventListener('load', () => {
            const lang = localStorage.getItem('marocsafe_lang') || 'en';
            try {
                const iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
                const iframeWin = iframe.contentWindow;
                const gd = iframeDoc.querySelector('.plotly-graph-div');
                if (gd && iframeWin.Plotly) {
                    translatePlotlyChart(gd, iframeWin.Plotly, lang, iframe.getAttribute('src'));
                }
            } catch (e) {}
        });
    });
});

// ════════════════════════════════════════════
// LANGUAGE TOGGLE (EN / FR) & i18n
// ════════════════════════════════════════════
const DICTIONARY_EN_TO_FR = {
    "Home": "Accueil",
    "Dashboard": "Tableau de Bord",
    "Map": "Carte",
    "Predictions": "Prédictions",
    "Alerts": "Alertes",
    "Recommendations": "Recommandations",
    
    "Analytical Dashboard": "Tableau de Bord Analytique",
    "Interactive Accident Map": "Carte Interactive des Accidents",
    "Interactive Map": "Carte Interactive",
    "Real-Time Alert System": "Système d'Alertes en Temps Réel",
    
    "Period": "Période",
    "Year": "Année",
    "Region": "Région",
    "Severity": "Gravité",
    "All regions": "Toutes les régions",
    "All": "Toutes",
    "Filter": "Filtrer",
    "Apply": "Appliquer",
    
    "Light": "Léger",
    "Serious": "Grave",
    "Fatal": "Mortel",
    
    "Total Accidents": "Total Accidents",
    "Total Injured": "Total Blessés",
    "Total Deaths": "Total Décès",
    "ML Accuracy": "Précision ML",
    
    "Accidents by Hour": "Accidents par Heure",
    "Accidents by Day": "Accidents par Jour",
    "Monthly Trend": "Tendance Mensuelle",
    "Severity Distribution": "Distribution de Gravité",
    "Accidents by Region": "Accidents par Région",
    "Weather vs Accidents": "Météo vs Accidents",
    "Accident Causes": "Causes des Accidents",
    "Yearly Evolution": "Évolution Annuelle",
    
    "Interactive Heatmaps": "Heatmaps Interactives",
    "Hour × Day": "Heure × Jour",
    "Region × Severity": "Région × Gravité",
    "Weather × Road": "Météo × Route",
    "Month × Hour": "Mois × Heure",
    "Geographic Heatmap (Plotly)": "Carte de Chaleur Géographique (Plotly)",
    "Feature Importance (ML)": "Importance des Caractéristiques (ML)",

    "Loading map...": "Chargement de la carte...",
    "Loading...": "Chargement...",
    
    "Alert System | © 2024 EST Maroc": "Système d'Alertes | © 2024 EST Maroc",
    "Analytical Dashboard | © 2024 EST Maroc": "Tableau de Bord Analytique | © 2024 EST Maroc",
    "Interactive Map | © 2024 EST Maroc": "Carte Interactive | © 2024 EST Maroc",
    "Recommendations | © 2024 EST Maroc": "Recommandations | © 2024 EST Maroc",

    // Alerts Page
    "Red Alerts": "Alertes Rouges",
    "Orange Alerts": "Alertes Orange",
    "Preventive Alerts": "Alertes Préventives",
    "Resolved (30d)": "Résolues (30j)",
    "Active Alerts": "Alertes Actives",
    "RED ALERT": "ALERTE ROUGE",
    "IMMEDIATE ALERT": "ALERTE IMMÉDIATE",
    "ORANGE ALERT": "ALERTE ORANGE",
    "PREVENTIVE ALERT": "ALERTE PRÉVENTIVE",
    "Risk score": "Score de risque",
    "Confidence": "Confiance",
    "Action: Deploy road safety units immediately": "Action: Déployer unités de sécurité routière immédiatement",
    "4 accidents in the same zone within 24h": "4 accidents dans la même zone en 24h",
    "Action: Urgent preventive intervention": "Action: Intervention préventive urgente",
    "Action: Increased surveillance recommended": "Action: Surveillance accrue recommandée",
    "Action: Additional patrols recommended": "Action: Patrouilles supplémentaires recommandées",
    "Bad weather conditions (Heavy rain) + high risk zone": "Mauvaises conditions météo (Heavy rain) + zone à haut risque",
    "Action: Reinforce signaling and reduce speed limits": "Action: Renforcer la signalisation et réduire les limites de vitesse",
    "Send an Alert": "Envoyer une Alerte",
    "Send Alert": "Envoyer l'Alerte",
    "Alert description...": "Description de l'alerte...",
    "History": "Historique",
    "Resolved": "Résolu",
    "Red": "Rouge",
    "Orange": "Orange",
    "Preventive": "Préventif",
    "Recipients": "Destinataires",
    "12 minutes ago": "Il y a 12 minutes",
    "28 minutes ago": "Il y a 28 minutes",
    "1 hour ago": "Il y a 1 heure",
    "2 hours ago": "Il y a 2 heures",
    "3 hours ago": "Il y a 3 heures",

    // Recommendations Page
    "Recommendations to Authorities": "Recommandations aux Autorités",
    "Critical": "Critique",
    "High Priority": "Haute Priorité",
    "Medium Priority": "Moyenne Priorité",
    "In Progress": "En Cours",
    "Priority Interventions": "Interventions Prioritaires",
    
    // Recommendation Items
    "Install automatic radars on N1 near Casablanca": "Installer des radars automatiques sur N1 près de Casablanca",
    "Deploy automated radar systems at the 5 most dangerous segments of the N1 between Casablanca and Rabat. Excessive speed represents 20% of accident causes.": "Déployer des systèmes radar automatisés aux 5 segments les plus dangereux de la N1 entre Casablanca et Rabat. La vitesse excessive représente 20% des causes d'accidents.",
    "Mobile trauma units on the Tanger-Tetouan corridor": "Unités mobiles de trauma sur le corridor Tanger-Tétouan",
    "Station 3 mobile emergency medical units along the Tanger-Tetouan highway corridor for rapid response. Current average response time is 45 minutes.": "Stationner 3 unités médicales d'urgence mobiles le long du corridor autoroutier Tanger-Tétouan pour une réponse rapide. Le temps de réponse moyen actuel est de 45 minutes.",
    "Safety barriers on N10 — mountain passes of Agadir": "Glissières de sécurité sur N10 — cols de montagne d'Agadir",
    "Install steel safety barriers on 8 km of mountain bends of the N10 identified as high-risk zones for road departures.": "Installer des glissières en acier sur 8 km de virages de montagne de la N10 identifiés comme zones à haut risque de sortie de route.",
    "Reinforced police patrols on A1 during peak hours": "Patrouilles de police renforcées sur A1 aux heures de pointe",
    "Deploy additional traffic police units during peak hours (7:00-9:00, 17:00-20:00) on the A1 highway. Approved by authorities.": "Déployer des unités de police de la circulation supplémentaires pendant les heures de pointe (7h-9h, 17h-20h) sur l'autoroute A1. Approuvé par les autorités.",
    "LED lighting on N9 through Marrakech-Safi": "Éclairage LED sur N9 à travers Marrakech-Safi",
    "Install LED street lighting on 15 km of N9 segments identified as high-risk zones for night accidents.": "Installer un éclairage routier LED sur 15 km de segments de la N9 identifiés comme zones à haut risque pour les accidents nocturnes.",
    "Resurfacing of the N8 through Fes-Meknes": "Resurfaçage de la N8 à travers Fès-Meknès",
    "Complete resurfacing of deteriorated sections of the N8 to eliminate potholes and improve drainage.": "Resurfaçage complet des sections détériorées de la N8 pour éliminer les nids-de-poule et améliorer le drainage.",
    "School zone safety campaign in Rabat": "Campagne de sécurité en zone scolaire à Rabat",
    "Launch a 3-month awareness campaign targeting school zones in the Rabat-Sale metropolis.": "Lancer une campagne de sensibilisation de 3 mois ciblant les zones scolaires dans la métropole Rabat-Salé.",
    "30 km/h zones in downtown Casablanca": "Zones 30 km/h au centre-ville de Casablanca",
    "Create reduced speed zones in the 10 most accident-prone urban intersections in downtown Casablanca.": "Créer des zones à vitesse réduite dans les 10 intersections urbaines les plus accidentogènes du centre de Casablanca.",

    "-35% speed-related accidents": "-35% accidents vitesse",
    "-30% mortality rate": "-30% taux de mortalité",
    "-60% fatal road departures": "-60% sorties de route mortelles",
    "-20% violations": "-20% infractions",
    "-40% night accidents": "-40% accidents nocturnes",
    "-25% road-related accidents": "-25% accidents liés à la route",
    "-15% pedestrian accidents": "-15% piétons accidentés",
    "-50% targeted pedestrian deaths": "-50% décès piétons ciblés",

    "Proposed": "Proposé",
    "Approved": "Approuvé",
    "In progress": "En cours",
    
    // Cost-Benefit Table
    "Cost-Benefit Analysis": "Analyse Coût-Bénéfice",
    "Type": "Type",
    "Count": "Nombre",
    "Estimated Total Cost": "Coût Total Estimé",
    "Expected Impact": "Impact Attendu",
    "Significant reduction in accidents and deaths": "Réduction significative des accidents et décès",
    "-35 to -60% targeted accidents": "-35 à -60% d'accidents ciblés",
    "-20% traffic violations": "-20% d'infractions",
    "-15% pedestrian accidents": "-15% piétons accidentés",
    "-50% targeted pedestrian deaths": "-50% décès piétons ciblés",

    // Home Page
    "National Road Accident Prevention System": "Système National de Prévention des Accidents de la Route",
    "National Road Accident<br>Prevention System": "Système National de Prévention<br>des Accidents Routiers",
    "AI-powered platform for prediction, analysis and prevention of road accidents in the Kingdom of Morocco.": "Plateforme basée sur l'IA pour la prédiction, l'analyse et la prévention des accidents de la route au Royaume du Maroc.",
    "People Injured": "Personnes Blessées",
    "Deaths": "Décès",
    "High-Risk Zones": "Zones à Haut Risque",
    "identified by ML": "identifiées par ML",
    "ongoing": "en cours",
    "Quick Access": "Accès Rapide",
    "Visualize trends, causes and accident distributions through 10+ interactive charts.": "Visualisez les tendances, les causes et les distributions d'accidents grâce à plus de 10 graphiques interactifs.",
    "Explore Morocco's accident hotspots with heat layers and ML prediction markers.": "Explorez les points noirs d'accidents au Maroc avec des cartes de chaleur et des marqueurs prédictifs.",
    "Get real-time risk predictions based on Random Forest, XGBoost and LSTM models.": "Obtenez des prédictions de risques en temps réel basées sur les modèles Random Forest, XGBoost et LSTM.",
    "About the Project": "À propos du Projet",
    "Final Year Project (PFE)": "Projet de Fin d'Études (PFE)",
    "This project was developed as a Data Analytics PFE at the": "Ce projet a été développé en tant que PFE Data Analytics à l'",
    "It combines data analysis, machine learning and interactive visualization to create a national road accident prevention system.": "Il combine analyse de données, machine learning et visualisation interactive pour créer un système national de prévention.",
    "Methodology": "Méthodologie",
    "15,000+ accident records analyzed": "Plus de 15 000 dossiers d'accidents analysés",
    "3 classification models compared": "3 modèles de classification comparés",
    "DBSCAN & KMeans clustering for risk zones": "Clustering DBSCAN & KMeans pour les zones à risque",
    "ARIMA + LSTM time-series forecasting": "Prévisions de séries temporelles ARIMA + LSTM",
    "16+ interactive visualizations": "Plus de 16 visualisations interactives",
    "Automated multi-level alert system": "Système d'alerte automatisé multi-niveaux",
    "© 2024 — Final Year Project | École Supérieure de Technologie, Morocco": "© 2024 — Projet de Fin d'Études | École Supérieure de Technologie, Maroc",
    "GitHub · Data based on WHO & NARSA reports": "GitHub · Données basées sur les rapports de l'OMS & de la NARSA",

    // Dashboard Page Additional Elements
    "Severity Distribution": "Distribution de la Gravité",
    "Accidents by Region": "Accidents par Région",
    "Geographic Accident Heatmap (Plotly)": "Carte de Chaleur Géographique (Plotly)",
    "Interactive map of road accidents in Morocco with heat layers and predictive hotspots.": "Carte interactive des accidents routiers au Maroc avec couches de chaleur et hotspots prédictifs."
};

const DICTIONARY_FR_TO_EN = {};
for (let key in DICTIONARY_EN_TO_FR) {
    DICTIONARY_FR_TO_EN[DICTIONARY_EN_TO_FR[key]] = key;
}

function initLanguageToggle() {
    const toggle = document.getElementById('langToggle');
    if (!toggle) return;

    const buttons = toggle.querySelectorAll('.btn');
    // Default to EN
    const savedLang = localStorage.getItem('marocsafe_lang') || 'en';

    setLanguage(savedLang, true);
    
    buttons.forEach(btn => {
        if (btn.dataset.lang === savedLang) btn.classList.add('active');
        else btn.classList.remove('active');

        btn.addEventListener('click', () => {
            if (btn.classList.contains('active')) return;
            buttons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            setLanguage(btn.dataset.lang, false);
        });
    });
}

function replaceTextInNode(node, map) {
    if (node.nodeType === 3) {
        let text = node.nodeValue;
        if (!text.trim()) return;
        
        let newText = text;
        const keys = Object.keys(map).sort((a, b) => b.length - a.length);
        for (let key of keys) {
            if (newText.includes(key)) {
                newText = newText.split(key).join(map[key]);
            }
        }
        if (newText !== text) {
            node.nodeValue = newText;
        }
    } else if (node.nodeType === 1 && !['SCRIPT', 'STYLE', 'IFRAME'].includes(node.nodeName)) {
        node.childNodes.forEach(child => replaceTextInNode(child, map));
        
        if (node.hasAttribute('placeholder')) {
            let text = node.getAttribute('placeholder');
            let newText = text;
            const keys = Object.keys(map).sort((a, b) => b.length - a.length);
            for (let key of keys) {
                if (newText.includes(key)) {
                    newText = newText.split(key).join(map[key]);
                }
            }
            if (newText !== text) node.setAttribute('placeholder', newText);
        }
    }
}

function setLanguage(lang, isInit = false) {
    localStorage.setItem('marocsafe_lang', lang);
    document.documentElement.setAttribute('lang', lang);

    // Only translate text if we actually need to change text elements
    if (!(isInit && lang === 'en')) {
        const map = lang === 'fr' ? DICTIONARY_EN_TO_FR : DICTIONARY_FR_TO_EN;
        replaceTextInNode(document.body, map);
    }
    
    // Dispatch event to notify map.js, charts.js, etc.
    window.dispatchEvent(new CustomEvent('languageChanged', { detail: lang }));
    
    // Update already loaded Plotly iframes
    translateIframes(lang);
}

// ════════════════════════════════════════════
// SCROLL ANIMATIONS (Intersection Observer)
// ════════════════════════════════════════════
function initAnimations() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.card-panel, .chart-container, .alert-card').forEach(el => {
        observer.observe(el);
    });
}

// ════════════════════════════════════════════
// ANIMATED NUMBER COUNTERS
// ════════════════════════════════════════════
function initNumberCounters() {
    document.querySelectorAll('.kpi-value').forEach(el => {
        const text = el.textContent.trim();
        const hasPercent = text.includes('%');
        const numericStr = text.replace(/[,%]/g, '');
        const target = parseFloat(numericStr);

        if (isNaN(target)) return;

        const hasComma = text.includes(',');
        const duration = 1500;
        const start = performance.now();

        function animate(now) {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            // Ease out cubic
            const eased = 1 - Math.pow(1 - progress, 3);
            let current = target * eased;

            if (hasPercent) {
                el.textContent = current.toFixed(1) + '%';
            } else if (hasComma) {
                el.textContent = Math.round(current).toLocaleString('en-US');
            } else {
                el.textContent = Math.round(current).toLocaleString('en-US');
            }

            if (progress < 1) requestAnimationFrame(animate);
        }

        requestAnimationFrame(animate);
    });
}

// ════════════════════════════════════════════
// FILTER HELPERS
// ════════════════════════════════════════════
function applyFilters() {
    // In production, this would make AJAX calls to the PHP API
    // For demo, we show a notification
    showNotification('Filtres appliqués avec succès', 'success');
}

function applyMapFilters() {
    showNotification('Filtres de carte appliqués', 'success');
}

// ════════════════════════════════════════════
// NOTIFICATION TOAST
// ════════════════════════════════════════════
function showNotification(message, details = '', type = 'info') {
    // If only two arguments are passed and the second is a type
    if (!type && (details === 'success' || details === 'error' || details === 'warning' || details === 'info' || details === 'danger')) {
        type = details;
        details = '';
    }
    if (!type) type = 'info';
    if (type === 'danger') type = 'error';

    const toast = document.createElement('div');
    const colorMap = {
        success: 'var(--success)',
        error: 'var(--danger)',
        warning: 'var(--warning)',
        info: 'var(--accent)'
    };

    toast.style.cssText = `
        position: fixed; top: 80px; right: 20px; z-index: 9999;
        background: var(--primary-dark); border: 1px solid ${colorMap[type]};
        border-left: 4px solid ${colorMap[type]};
        color: white; padding: 12px 20px; border-radius: 8px;
        font-size: 0.9rem; box-shadow: 0 4px 20px rgba(0,0,0,0.4);
        animation: fadeIn 0.3s ease; max-width: 350px;
        font-family: 'Inter', sans-serif;
    `;
    toast.innerHTML = `<strong style="display:block;margin-bottom:2px;">${message}</strong>${details ? `<span style="font-size:0.8rem;opacity:0.85;">${details}</span>` : ''}`;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(20px)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// ════════════════════════════════════════════
// UTILITY: Format numbers
// ════════════════════════════════════════════
function formatNumber(num) {
    return num.toLocaleString('fr-FR');
}

function formatPercent(num) {
    return (num * 100).toFixed(1) + '%';
}

// ════════════════════════════════════════════
// PLOTLY IFRAME DYNAMIC TRANSLATION
// ════════════════════════════════════════════
function translateIframes(lang) {
    document.querySelectorAll('iframe').forEach(iframe => {
        try {
            const iframeDoc = iframe.contentDocument || iframe.contentWindow.document;
            const iframeWin = iframe.contentWindow;
            const gd = iframeDoc.querySelector('.plotly-graph-div');
            if (gd && iframeWin.Plotly) {
                translatePlotlyChart(gd, iframeWin.Plotly, lang, iframe.getAttribute('src'));
            }
        } catch (e) {
            console.warn("Could not translate iframe: ", e);
        }
    });
}

function translatePlotlyChart(gd, Plotly, lang, src) {
    const isFr = (lang === 'fr');
    
    if (src.includes('heatmap_hour_day.html')) {
        const title = isFr ? '🕐 Heatmap Heure × Jour de la Semaine' : '🕐 Heatmap Hour × Day of the Week';
        const days = isFr 
            ? ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'] 
            : ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
        
        Plotly.restyle(gd, { y: [days] });
        Plotly.relayout(gd, { 'title.text': title });
        
    } else if (src.includes('heatmap_region_severity.html')) {
        const title = isFr ? '🗺️ Heatmap Région × Gravité' : '🗺️ Heatmap Region × Severity';
        const sevs = isFr ? ['Léger', 'Grave', 'Mortel'] : ['Light', 'Serious', 'Fatal'];
        
        Plotly.restyle(gd, { x: [sevs] });
        Plotly.relayout(gd, { 'title.text': title });
        
    } else if (src.includes('heatmap_weather_road.html')) {
        const title = isFr ? '🌦️ Heatmap Météo × État de la Route' : '🌦️ Heatmap Weather × Road Condition';
        const roads = isFr 
            ? ['Sec', 'Gravier', 'Verglacé', 'Nids-de-poule', 'En chantier', 'Mouillé']
            : ['Dry', 'Gravel', 'Icy', 'Potholes', 'Under construction', 'Wet'];
        const weathers = isFr
            ? ['Dégagé', 'Nuageux', 'Brouillard', 'Forte pluie', 'Pluie', 'Tempête de sable', 'Venteux']
            : ['Clear', 'Cloudy', 'Fog', 'Heavy rain', 'Rain', 'Sandstorm', 'Windy'];
            
        Plotly.restyle(gd, { x: [roads], y: [weathers] });
        Plotly.relayout(gd, { 'title.text': title });
        
    } else if (src.includes('heatmap_month_hour.html')) {
        const title = isFr ? '📅 Heatmap Mois × Heure' : '📅 Heatmap Month × Hour';
        const months = isFr
            ? ["Jan", "Fév", "Mar", "Avr", "Mai", "Jun", "Jul", "Aoû", "Sep", "Oct", "Nov", "Déc"]
            : ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
            
        Plotly.restyle(gd, { y: [months] });
        Plotly.relayout(gd, { 'title.text': title });
        
    } else if (src.includes('feature_importance_plotly.html')) {
        const title = isFr ? '🎯 Importance des Caractéristiques (Random Forest)' : '🎯 Feature Importance (Random Forest)';
        const labelsEn = ["Road Risk Score","Time Risk Score","Temperature","Longitude","Latitude","Weather Risk Score","Combined Risk Score","Driver Age","Hour","Month","Vehicle Type Encoded","Day Of Week Num","Region Encoded","Weather Condition Encoded","Road Type Encoded"];
        const labelsFr = [
            "Score de risque de la route",
            "Score de risque temporel",
            "Température",
            "Longitude",
            "Latitude",
            "Score de risque météo",
            "Score de risque combiné",
            "Âge du conducteur",
            "Heure",
            "Mois",
            "Type de véhicule encodé",
            "Numéro du jour de la semaine",
            "Région encodée",
            "Condition météo encodée",
            "Type de route encodé"
        ];
        
        Plotly.restyle(gd, { y: [isFr ? labelsFr : labelsEn] });
        Plotly.relayout(gd, { 'title.text': title });
        
    } else if (src.includes('heatmap_geographic.html')) {
        const title = isFr ? '🔥 Carte de Chaleur Géographique des Accidents' : '🔥 Geographic Accident Heatmap';
        Plotly.relayout(gd, { 'title.text': title });
    }
}
