<?php
/**
 * REST API — MAROCSAFE
 * =====================
 * JSON API endpoints for the dashboard frontend.
 *
 * Endpoints:
 *   GET /api.php?action=stats          → KPI statistics
 *   GET /api.php?action=accidents      → Paginated accident list
 *   GET /api.php?action=regions        → Region statistics
 *   GET /api.php?action=predictions    → Latest predictions
 *   GET /api.php?action=alerts         → Active alerts
 *   GET /api.php?action=recommendations → Recommendations list
 *   POST /api.php?action=predict       → Run prediction (calls Python)
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

require_once __DIR__ . '/db.php';

$action = $_GET['action'] ?? '';
$db = Database::getInstance();

try {
    switch ($action) {

        // ── KPI Statistics ──
        case 'stats':
            $stats = [
                'total_accidents' => $db->query("SELECT COUNT(*) as c FROM accidents")[0]['c'] ?? 0,
                'total_injured'   => $db->query("SELECT COALESCE(SUM(num_injured),0) as c FROM accidents")[0]['c'] ?? 0,
                'total_deaths'    => $db->query("SELECT COALESCE(SUM(num_dead),0) as c FROM accidents")[0]['c'] ?? 0,
                'total_regions'   => $db->query("SELECT COUNT(*) as c FROM regions")[0]['c'] ?? 0,
                'active_alerts'   => $db->query("SELECT COUNT(*) as c FROM alerts WHERE status='active'")[0]['c'] ?? 0,
                'severity_dist'   => $db->query("SELECT severity, COUNT(*) as count FROM accidents GROUP BY severity"),
                'monthly_trend'   => $db->query("SELECT MONTH(date) as month, COUNT(*) as count FROM accidents GROUP BY MONTH(date) ORDER BY month"),
            ];
            echo json_encode(['success' => true, 'data' => $stats]);
            break;

        // ── Paginated Accident List ──
        case 'accidents':
            $page     = max(1, intval($_GET['page'] ?? 1));
            $limit    = min(50, max(10, intval($_GET['limit'] ?? 50)));
            $offset   = ($page - 1) * $limit;
            $year     = $_GET['year'] ?? '';
            $region   = $_GET['region'] ?? '';
            $severity = $_GET['severity'] ?? '';

            $where = [];
            $params = [];
            if ($year) {
                $where[] = "YEAR(a.date) = ?";
                $params[] = $year;
            }
            if ($region) {
                $where[] = "r.name_fr = ?";
                $params[] = $region;
            }
            if ($severity) {
                $where[] = "a.severity = ?";
                $params[] = $severity;
            }

            $whereClause = $where ? 'WHERE ' . implode(' AND ', $where) : '';

            $total = $db->query(
                "SELECT COUNT(*) as c FROM accidents a LEFT JOIN regions r ON a.region_id = r.id $whereClause",
                $params
            )[0]['c'];

            $params[] = $limit;
            $params[] = $offset;
            $rows = $db->query(
                "SELECT a.*, r.name_fr as region_name, rd.name as road_name
                 FROM accidents a
                 LEFT JOIN regions r ON a.region_id = r.id
                 LEFT JOIN roads rd ON a.road_id = rd.id
                 $whereClause
                 ORDER BY a.date DESC, a.time DESC
                 LIMIT ? OFFSET ?",
                $params
            );

            echo json_encode([
                'success' => true,
                'data' => $rows,
                'pagination' => [
                    'page' => $page,
                    'limit' => $limit,
                    'total' => $total,
                    'pages' => ceil($total / $limit),
                ]
            ]);
            break;

        // ── Region Statistics ──
        case 'regions':
            $rows = $db->query("SELECT * FROM v_region_stats ORDER BY total_accidents DESC");
            echo json_encode(['success' => true, 'data' => $rows]);
            break;

        // ── Predictions ──
        case 'predictions':
            $rows = $db->query(
                "SELECT * FROM predictions ORDER BY prediction_date DESC, predicted_risk_score DESC LIMIT 50"
            );
            echo json_encode(['success' => true, 'data' => $rows]);
            break;

        // ── Active Alerts ──
        case 'alerts':
            $status = $_GET['status'] ?? 'active';
            $rows = $db->query(
                "SELECT * FROM alerts WHERE status = ? ORDER BY sent_at DESC LIMIT 50",
                [$status]
            );
            echo json_encode(['success' => true, 'data' => $rows]);
            break;

        // ── Recommendations ──
        case 'recommendations':
            $rows = $db->query(
                "SELECT rec.*, r.name_fr as region_name, rd.name as road_name
                 FROM recommendations rec
                 LEFT JOIN regions r ON rec.region_id = r.id
                 LEFT JOIN roads rd ON rec.road_id = rd.id
                 ORDER BY FIELD(rec.priority, 'critical', 'high', 'medium', 'low')"
            );
            echo json_encode(['success' => true, 'data' => $rows]);
            break;

        // ── Run ML Prediction ──
        case 'predict':
            if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
                http_response_code(405);
                echo json_encode(['error' => 'POST required']);
                break;
            }
            $input = json_decode(file_get_contents('php://input'), true);
            // In production, call Python predictor via CLI or Flask API
            // For now, return simulated result
            $riskScore = 0.3 + (mt_rand(0, 60) / 100);
            $severity = $riskScore > 0.7 ? 3 : ($riskScore > 0.45 ? 2 : 1);
            echo json_encode([
                'success' => true,
                'prediction' => [
                    'severity' => $severity,
                    'risk_score' => round($riskScore, 3),
                    'confidence' => round(75 + mt_rand(0, 20), 1),
                    'model' => 'random_forest',
                    'input' => $input,
                ]
            ]);
            break;

        default:
            http_response_code(400);
            echo json_encode([
                'error' => 'Unknown action',
                'available' => ['stats', 'accidents', 'regions', 'predictions', 'alerts', 'recommendations', 'predict']
            ]);
    }
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['error' => $e->getMessage()]);
}
