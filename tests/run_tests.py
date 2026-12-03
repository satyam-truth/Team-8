import sys
import os
import time

# Ensure backend directory is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

import test_api

def run_all_tests():
    test_functions = [
        ("Test 1: Normal readings display without alert", test_api.test_1_normal_readings_do_not_generate_alert),
        ("Test 2: Temperature threshold exceedance creates alert", test_api.test_2_temperature_threshold_exceedance_creates_alert),
        ("Test 3: Gradual vibration drift detected", test_api.test_3_gradual_vibration_drift_detected),
        ("Test 4: Data quality flags handled", test_api.test_4_data_quality_flags_handled),
        ("Test 5: Empty time range displays empty state", test_api.test_5_empty_time_range_displays_empty_state),
        ("Test 6: IoT connector retry behavior bounded", test_api.test_6_iot_connector_retry_behavior_is_bounded),
        ("Test 7: Invalid LLM output does not create task", test_api.test_7_invalid_or_incomplete_llm_output_does_not_create_task),
        ("Test 8: Engineer review/edit/approve/reject audited", test_api.test_8_engineer_can_review_edit_approve_reject_and_audited),
        ("Test 9: Approved diagnosis creates task with idempotency", test_api.test_9_approved_diagnosis_creates_task_with_idempotency),
        ("Test 10: Unauthorized roles restricted via API", test_api.test_10_unauthorized_roles_cannot_perform_restricted_actions),
        ("Test 11: Task updates and closure audited", test_api.test_11_task_updates_and_closure_audited),
        ("Test 12: Manager metrics use documented definitions", test_api.test_12_manager_metrics_use_documented_definitions),
        ("Test 13: Health and integration status behave correctly", test_api.test_13_health_and_integration_status),
    ]

    print("=" * 70, flush=True)
    print("RUNNING AUTOMATED IOT FAULT DIAGNOSIS VERIFICATION SUITE", flush=True)
    print("=" * 70, flush=True)

    passed = 0
    failed = 0
    start_total = time.time()

    for name, func in test_functions:
        t0 = time.time()
        try:
            func()
            elapsed = time.time() - t0
            print(f"[PASS] {name} ({elapsed:.3f}s)", flush=True)
            passed += 1
        except Exception as e:
            elapsed = time.time() - t0
            print(f"[FAIL] {name} ({elapsed:.3f}s) - ERROR: {e}", flush=True)
            failed += 1

    total_time = time.time() - start_total
    print("=" * 70, flush=True)
    print(f"TEST RESULTS: {passed} PASSED, {failed} FAILED in {total_time:.2f} seconds", flush=True)
    print("=" * 70, flush=True)

    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    run_all_tests()
