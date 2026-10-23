-- ════════════════════════════════════════════════════════════════
-- SEED DATA — Moroccan Road Accident Prevention System
-- ════════════════════════════════════════════════════════════════

USE moroccan_accidents;

-- ─────────────────────────────────────────
-- REGIONS (12 Moroccan administrative regions)
-- ─────────────────────────────────────────
INSERT INTO regions (name_fr, name_ar, population, area_km2, risk_score) VALUES
('Casablanca-Settat',           'الدار البيضاء-سطات',          6862000, 19448, 0.850),
('Rabat-Salé-Kénitra',          'الرباط-سلا-القنيطرة',         4580000, 18194, 0.780),
('Marrakech-Safi',              'مراكش-آسفي',                  4520000, 39167, 0.720),
('Fès-Meknès',                  'فاس-مكناس',                   4236000, 40075, 0.690),
('Tanger-Tétouan-Al Hoceïma',   'طنجة-تطوان-الحسيمة',          3556000, 11570, 0.650),
('Souss-Massa',                 'سوس-ماسة',                    2676000, 53789, 0.580),
('Oriental',                    'الشرق',                       2314000, 82820, 0.520),
('Béni Mellal-Khénifra',        'بني ملال-خنيفرة',             2520000, 28374, 0.490),
('Drâa-Tafilalet',              'درعة-تافيلالت',               1635000, 88836, 0.420),
('Guelmim-Oued Noun',           'كلميم-واد نون',               433000,  46108, 0.350),
('Laâyoune-Sakia El Hamra',     'العيون-الساقية الحمراء',      367000,  140018, 0.280),
('Dakhla-Oued Ed-Dahab',        'الداخلة-وادي الذهب',          142000,  142865, 0.200);

-- ─────────────────────────────────────────
-- ROADS (Major Moroccan roads)
-- ─────────────────────────────────────────
INSERT INTO roads (name, type, speed_limit, num_lanes, `condition`, risk_level) VALUES
('N1',  'national',   100, 2, 'Good', 0.800),
('N2',  'national',   100, 2, 'Good', 0.600),
('N6',  'national',   100, 2, 'Fair', 0.500),
('N8',  'national',   100, 2, 'Good', 0.700),
('N9',  'national',   100, 2, 'Fair', 0.750),
('N10', 'national',    80, 2, 'Good', 0.500),
('N13', 'national',    80, 2, 'Fair', 0.400),
('A1',  'autoroute',  120, 4, 'Good', 0.600),
('A2',  'autoroute',  120, 4, 'Good', 0.500),
('A3',  'autoroute',  120, 4, 'Good', 0.650),
('A5',  'autoroute',  120, 4, 'Good', 0.450),
('A7',  'autoroute',  120, 4, 'Good', 0.550),
('R301','regional',    60, 2, 'Fair', 0.350),
('R401','regional',    60, 2, 'Fair', 0.300),
('P2000','provincial', 60, 1, 'Poor', 0.500),
('Urban Road','urban', 40, 2, 'Good', 0.550);

-- ─────────────────────────────────────────
-- SAMPLE RECOMMENDATIONS
-- ─────────────────────────────────────────
INSERT INTO recommendations (region_id, road_id, type, title, description, priority, estimated_cost, estimated_impact, status) VALUES
(1, 1, 'infrastructure', 'Install speed cameras on N1 near Casablanca', 'Deploy automated radar systems at the 5 highest-risk segments of N1 highway between Casablanca and Rabat.', 'critical', '2,500,000 MAD', 'Expected 35% reduction in speed-related accidents', 'proposed'),
(1, 8, 'enforcement', 'Increase police patrols on A1 during peak hours', 'Deploy additional traffic police units during rush hours (7-9 AM, 5-8 PM) on A1 motorway.', 'high', '800,000 MAD/year', 'Expected 20% reduction in traffic violations', 'approved'),
(3, 5, 'infrastructure', 'Improve lighting on N9 through Marrakech-Safi', 'Install LED street lighting on 15 km of N9 highway segments identified as high-risk zones for night accidents.', 'high', '3,200,000 MAD', 'Expected 40% reduction in night-time accidents', 'proposed'),
(2, NULL, 'education', 'School zone safety awareness campaign in Rabat', 'Launch a 3-month awareness campaign targeting school zones in Rabat-Salé metropolitan area.', 'medium', '150,000 MAD', 'Expected 15% reduction in pedestrian accidents near schools', 'in_progress'),
(4, 4, 'infrastructure', 'Road resurfacing on N8 through Fès-Meknès', 'Complete resurfacing of deteriorated sections of N8 highway to eliminate potholes and improve drainage.', 'high', '5,000,000 MAD', 'Expected 25% reduction in road-condition-related accidents', 'proposed'),
(5, NULL, 'emergency', 'Deploy mobile trauma units on Tanger-Tétouan corridor', 'Station 3 mobile emergency medical units along the Tanger-Tétouan highway corridor for rapid response.', 'critical', '1,800,000 MAD', 'Expected 30% reduction in fatality rate through faster response', 'proposed'),
(1, 16, 'policy', 'Implement 30 km/h zones in Casablanca city center', 'Create low-speed zones in the 10 most accident-prone urban intersections in downtown Casablanca.', 'medium', '500,000 MAD', 'Expected 50% reduction in pedestrian fatalities in target zones', 'proposed'),
(6, 6, 'infrastructure', 'Install guardrails on N10 mountain passes near Agadir', 'Install steel guardrails on 8 km of N10 mountain curves identified as high-risk for run-off-road accidents.', 'critical', '4,100,000 MAD', 'Expected 60% reduction in fatal run-off-road accidents', 'approved');

-- ─────────────────────────────────────────
-- ADMIN USER
-- ─────────────────────────────────────────
INSERT INTO users (username, email, password_hash, role) VALUES
('admin', 'admin@maroc-accidents.gov.ma', '$2y$10$placeholder_hash_replace_in_production', 'admin'),
('analyst', 'analyst@maroc-accidents.gov.ma', '$2y$10$placeholder_hash_replace_in_production', 'analyst');
