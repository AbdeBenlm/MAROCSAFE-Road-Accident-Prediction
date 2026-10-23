import os

frontend_dir = r"c:\Users\abdoa\Desktop\moroccan-accident-prevention\web\frontend"

replacements = {
    '<html lang="fr"': '<html lang="en"',
    'langToggle"><button class="btn" data-lang="en">EN</button><button class="btn" data-lang="fr">FR</button>': 'langToggle"><button class="btn active" data-lang="en">EN</button><button class="btn" data-lang="fr">FR</button>',
    'langToggle"><button class="btn active" data-lang="fr">FR</button>': 'langToggle"><button class="btn active" data-lang="en">EN</button><button class="btn" data-lang="fr">FR</button>',
    'Accueil': 'Home',
    'Tableau de Bord': 'Dashboard',
    'Carte Interactive des Accidents': 'Interactive Accident Map',
    'Carte Interactive': 'Interactive Map',
    'Carte': 'Map',
    'Prédictions': 'Predictions',
    'Alertes': 'Alerts',
    'Recommandations aux Autorités': 'Recommendations to Authorities',
    'Recommandations': 'Recommendations',
    'Tableau de Bord Analytique': 'Analytical Dashboard',
    'Système d\'Alertes en Temps Réel': 'Real-Time Alert System',
    'Système d\'Alertes': 'Alert System',
    'Période': 'Period',
    'Année': 'Year',
    'Région': 'Region',
    'Gravité': 'Severity',
    'Toutes les régions': 'All regions',
    'Toutes': 'All',
    'Filtrer': 'Filter',
    'Appliquer': 'Apply',
    'Léger': 'Light',
    'Grave': "Serious",
    'Mortel': 'Fatal',
    'Total Blessés': 'Total Injured',
    'Total Décès': 'Total Deaths',
    'Précision ML': 'ML Accuracy',
    'Accidents par Heure': 'Accidents by Hour',
    'Accidents par Jour': 'Accidents by Day',
    'Tendance Mensuelle': 'Monthly Trend',
    'Distribution de Gravité': 'Severity Distribution',
    'Accidents par Région': 'Accidents by Region',
    'Météo vs Accidents': 'Weather vs Accidents',
    'Causes des Accidents': 'Accident Causes',
    'Évolution Annuelle': 'Yearly Evolution',
    'Heatmaps Interactives': 'Interactive Heatmaps',
    'Heure × Jour': 'Hour × Day',
    'Région × Gravité': 'Region × Severity',
    'Météo × Route': 'Weather × Road',
    'Mois × Heure': 'Month × Hour',
    'Carte de Chaleur Géographique (Plotly)': 'Geographic Heatmap (Plotly)',
    'Importance des Caractéristiques (ML)': 'Feature Importance (ML)',
    'Chargement de la carte...': 'Loading map...',
    'Chargement...': 'Loading...',
    '© 2024 EST Maroc': '© 2024 EST Morocco',
    
    # Specific to predictions
    "Prédiction de Risque d'Accident": "Accident Risk Prediction",
    "Paramètres de Prédiction": "Prediction Parameters",
    "Heure": "Hour",
    "Jour": "Day",
    "Météo": "Weather",
    "Type de Route": "Road Type",
    "Lundi": "Monday",
    "Mardi": "Tuesday",
    "Mercredi": "Wednesday",
    "Jeudi": "Thursday",
    "Vendredi": "Friday",
    "Samedi": "Saturday",
    "Dimanche": "Sunday",
    "Clair": "Clear",
    "Nuageux": "Cloudy",
    "Pluie": "Rain",
    "Brouillard": "Fog",
    "Forte pluie": "Heavy rain",
    "Tempête de sable": "Sandstorm",
    "Autoroute": "Highway",
    "Nationale": "National",
    "Régionale": "Regional",
    "Urbaine": "Urban",
    "Âge du Conducteur": "Driver Age",
    "ans": "years",
    "Sexe": "Gender",
    "Homme": "Male",
    "Femme": "Female",
    "Nombre de Véhicules": "Number of Vehicles",
    "Lancer la Prédiction": "Run Prediction",
    "Résultat de l'Analyse ML": "ML Analysis Result",
    "Niveau de Risque:": "Risk Level:",
    "Score de risque:": "Risk score:",
    "Confiance du modèle:": "Model confidence:",
    "Véhicules:": "Vehicles:",
    "Action urgente requise": "Urgent action required",
    "Surveillance recommandée": "Surveillance recommended",
    "Risque modéré": "Moderate risk",
    "Prédictions ML": "ML Predictions",
    
    # Alerts specific
    "Alertes Rouges": "Red Alerts",
    "Alertes Orange": "Orange Alerts",
    "Alertes Préventives": "Preventive Alerts",
    "Résolues (30j)": "Resolved (30d)",
    "Alertes Actives": "Active Alerts",
    "ALERTE ROUGE": "RED ALERT",
    "ALERTE IMMÉDIATE": "IMMEDIATE ALERT",
    "ALERTE ORANGE": "ORANGE ALERT",
    "Il y a 12 minutes": "12 minutes ago",
    "Il y a 28 minutes": "28 minutes ago",
    "Il y a 1 heure": "1 hour ago",
    "Il y a 2 heures": "2 hours ago",
    "Confiance:": "Confidence:",
    "Action:": "Action:",
    "Résoudre": "Resolve",
    "Envoyer une Alerte": "Send an Alert",
    "Niveau": "Level",
    "Rouge (Critique)": "Red (Critical)",
    "Orange (Élevé)": "Orange (High)",
    "Préventif": "Preventive",
    "Description de l'alerte...": "Alert description...",
    "Destinataires": "Recipients",
    "Toutes les unités": "All units",
    "Police uniquement": "Police only",
    "Protection civile": "Civil protection",
    "Envoyer l'Alerte": "Send Alert",
    "Historique": "History",
    "Date": "Date",
    "Zone": "Zone",
    "Status": "Status",
    "En cours": "In progress",
    "Résolu": "Resolved",
    "Alerte Résolue": "Alert Resolved",
    "L'alerte a été marquée comme traitée.": "The alert has been marked as resolved.",
    "À l'instant": "Just now",
    
    # Recommendations specific
    "Critiques": "Critical",
    "Haute Priorité": "High Priority",
    "Moyenne Priorité": "Medium Priority",
    "En Cours": "In Progress",
    "Interventions Prioritaires": "Priority Interventions",
    "CRITIQUE": "CRITICAL",
    "HAUTE": "HIGH",
    "MOYENNE": "MEDIUM",
    "Proposé": "Proposed",
    "Approuvé": "Approved",
    "Infrastructure": "Infrastructure",
    "Application": "Enforcement",
    "Éducation": "Education",
    "Urgence": "Emergency",
    "Politique": "Policy",
    "Analyse Coût-Bénéfice": "Cost-Benefit Analysis",
    "Nombre": "Count",
    "Coût Total Estimé": "Estimated Total Cost",
    "Impact Attendu": "Expected Impact",
    "TOTAL": "TOTAL",
    "Interventions": "Interventions"
}

files_to_process = [
    "dashboard.html",
    "map.html",
    "predictions.html",
    "alerts.html",
    "recommendations.html"
]

for filename in files_to_process:
    filepath = os.path.join(frontend_dir, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        for fr_text, en_text in replacements.items():
            content = content.replace(fr_text, en_text)
            
        # specifically fix regions to include the missing ones in map.html and dashboard.html
        if filename in ["map.html", "dashboard.html", "predictions.html"]:
            regions_html = """<option value="">All regions</option>
                    <option>Casablanca-Settat</option>
                    <option>Rabat-Salé-Kénitra</option>
                    <option>Marrakech-Safi</option>
                    <option>Fès-Meknès</option>
                    <option>Tanger-Tétouan-Al Hoceïma</option>
                    <option>Souss-Massa</option>
                    <option>Oriental</option>
                    <option>Béni Mellal-Khénifra</option>
                    <option>Drâa-Tafilalet</option>
                    <option>Guelmim-Oued Noun</option>
                    <option>Laâyoune-Sakia El Hamra</option>
                    <option>Dakhla-Oued Ed-Dahab</option>"""
            
            # Find the select for regions and replace its options
            import re
            content = re.sub(r'<option value="">Toutes(?: les régions)?</option>[\s\S]*?(?=</select>)', regions_html + '\n                    ', content)
            
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            
print("Translation complete.")
