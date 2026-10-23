<?php
/**
 * Alert Management API — MAROCSAFE
 * ==================================
 * Handles alert CRUD and email notifications.
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

require_once __DIR__ . '/db.php';

$action = $_GET['action'] ?? '';
$db = Database::getInstance();

try {
    switch ($action) {

        // ── Get active alerts ──
        case 'active':
            $rows = $db->query(
                "SELECT * FROM alerts WHERE status = 'active' ORDER BY sent_at DESC"
            );
            echo json_encode(['success' => true, 'data' => $rows]);
            break;

        // ── Create new alert ──
        case 'create':
            if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
                http_response_code(405);
                echo json_encode(['error' => 'POST required']);
                break;
            }
            $input = json_decode(file_get_contents('php://input'), true);
            $db->execute(
                "INSERT INTO alerts (zone_id, severity, message, action_rec, risk_score, confidence, sent_to)
                 VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    $input['zone_id'] ?? 0,
                    $input['severity'] ?? 'ORANGE',
                    $input['message'] ?? '',
                    $input['action'] ?? '',
                    $input['risk_score'] ?? 0,
                    $input['confidence'] ?? 0,
                    $input['sent_to'] ?? '',
                ]
            );
            echo json_encode([
                'success' => true,
                'id' => $db->lastInsertId(),
                'message' => 'Alert created'
            ]);
            break;

        // ── Resolve alert ──
        case 'resolve':
            $id = intval($_GET['id'] ?? 0);
            if ($id <= 0) {
                http_response_code(400);
                echo json_encode(['error' => 'Invalid alert ID']);
                break;
            }
            $db->execute(
                "UPDATE alerts SET status = 'resolved', resolved_at = NOW() WHERE id = ?",
                [$id]
            );
            echo json_encode(['success' => true, 'message' => 'Alert resolved']);
            break;

        // ── Alert statistics ──
        case 'stats':
            $stats = [
                'total'    => $db->query("SELECT COUNT(*) as c FROM alerts")[0]['c'],
                'active'   => $db->query("SELECT COUNT(*) as c FROM alerts WHERE status='active'")[0]['c'],
                'resolved' => $db->query("SELECT COUNT(*) as c FROM alerts WHERE status='resolved'")[0]['c'],
                'by_severity' => $db->query(
                    "SELECT severity, COUNT(*) as count FROM alerts GROUP BY severity"
                ),
            ];
            echo json_encode(['success' => true, 'data' => $stats]);
            break;

        // ── Alert history ──
        case 'history':
            $limit = min(100, max(10, intval($_GET['limit'] ?? 50)));
            $rows = $db->query(
                "SELECT * FROM alerts ORDER BY sent_at DESC LIMIT ?",
                [$limit]
            );
            echo json_encode(['success' => true, 'data' => $rows]);
            break;

        default:
            echo json_encode([
                'error' => 'Unknown action',
                'available' => ['active', 'create', 'resolve', 'stats', 'history']
            ]);
    }
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['error' => $e->getMessage()]);
}
