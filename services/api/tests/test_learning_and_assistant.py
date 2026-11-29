# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for the 14-Lesson Beginner Academy and Offline + Optional AI Master Tailor."""

from unittest.mock import patch

from fastapi.testclient import TestClient

from tests.conftest import register_and_get_headers


def test_14_lesson_academy_progress_quiz_and_user_isolation(client: TestClient):
    headers_a, _ = register_and_get_headers(client, email="learner_a@example.com", full_name="Learner A")
    headers_b, _ = register_and_get_headers(client, email="learner_b@example.com", full_name="Learner B")

    # 1. All 14 lessons returned cleanly
    list_resp = client.get("/api/v1/learn/lessons", headers=headers_a)
    assert list_resp.status_code == 200
    body = list_resp.json()
    assert body["total_lessons"] == 14
    assert body["completed_lessons"] == 0
    assert len(body["lessons"]) == 14

    # 2. Fetch Lesson 1 full content (includes SVG diagram, drills, quiz without leaking answer keys)
    l1 = client.get("/api/v1/learn/lessons/1", headers=headers_a)
    assert l1.status_code == 200
    l1_data = l1.json()
    assert "<svg" in l1_data["diagram_svg"]
    assert len(l1_data["step_by_step_practice"]) >= 3
    assert "correct_index" not in l1_data["quiz"][0]

    # 3. Save practice drills + notes
    prog = client.put(
        "/api/v1/learn/lessons/1/progress",
        headers=headers_a,
        json={"status": "in_progress", "completed_drills": [0, 1], "notes": "Tested 45 deg bias stretch!"},
    )
    assert prog.status_code == 200
    assert prog.json()["progress"]["completed_drills"] == [0, 1]

    # 4. Submit Lesson 1 quiz with correct answers -> auto-marks lesson completed
    quiz_resp = client.post(
        "/api/v1/learn/lessons/1/quiz",
        headers=headers_a,
        json={"answers": {"l1_q1": 2, "l1_q2": 1}},
    )
    assert quiz_resp.status_code == 200
    q_data = quiz_resp.json()
    assert q_data["passed"] is True
    assert q_data["score_pct"] == 100
    assert q_data["progress"]["status"] == "completed"

    # 5. Learner B's progress remains completely isolated (0 completed!)
    list_b = client.get("/api/v1/learn/lessons", headers=headers_b)
    assert list_b.status_code == 200
    assert list_b.json()["completed_lessons"] == 0


def test_offline_master_tailor_pattern_grounding_provider_fallback_and_isolation(client: TestClient):
    headers_a, _ = register_and_get_headers(client, email="ai_user_a@example.com", full_name="Tailor A")
    headers_b, _ = register_and_get_headers(client, email="ai_user_b@example.com", full_name="Tailor B")

    # 1. Default settings MUST be free offline deterministic mode with no API key
    cfg = client.get("/api/v1/assistant/settings", headers=headers_a)
    assert cfg.status_code == 200
    assert cfg.json() == {"provider": "offline", "base_url": None, "model_name": None, "has_api_key": False}

    # 2. Generate a pattern run for Tailor A so Master Tailor can ground answers in verified numbers
    gen = client.post(
        "/api/v1/studio/generate",
        headers=headers_a,
        json={
            "garment_code": "straight_kurti",
            "unit": "in",
            "measurements": {
                "bust": 36.0,
                "waist": 30.0,
                "hip": 39.5,
                "shoulder_width": 14.5,
                "kurti_length": 42.0,
                "front_neck_depth": 6.5,
                "back_neck_depth": 7.5,
            },
            "fabric_config": {"fabric_width_inches": 44, "fabric_type": "cotton", "available_fabric_metres": 2.5},
        },
    )
    assert gen.status_code == 200
    run_id = gen.json()["run_id"]

    # 3. Ask Offline Master Tailor a fit question grounded in Tailor A's pattern run
    ask = client.post(
        "/api/v1/assistant/ask",
        headers=headers_a,
        json={
            "question": "My deep back kurti shoulder keeps slipping off — how do I fix it?",
            "pattern_run_id": run_id,
        },
    )
    assert ask.status_code == 200
    ans = ask.json()
    assert ans["provider_used"] == "offline"
    assert "shoulder" in ans["answer"].lower()
    assert any("Straight-Cut Kurti" in f for f in ans["verified_facts"])
    assert ans["related_lesson"] == 13

    # 4. Cross-account isolation: Tailor B CANNOT ground questions on Tailor A's pattern_run_id or see Tailor A's history
    cross = client.post(
        "/api/v1/assistant/ask",
        headers=headers_b,
        json={"question": "Inspect this pattern", "pattern_run_id": run_id},
    )
    assert cross.status_code == 404
    assert client.get("/api/v1/assistant/history", headers=headers_b).json() == []

    # 5. Optional Ollama provider configuration: never leaks api_key, gracefully falls back to offline if unreachable
    upd = client.put(
        "/api/v1/assistant/settings",
        headers=headers_a,
        json={
            "provider": "ollama",
            "base_url": "http://127.0.0.1:19999",
            "model_name": "llama3.1",
            "api_key": "local-optional-token",
        },
    )
    assert upd.status_code == 200
    assert upd.json()["provider"] == "ollama"
    assert upd.json()["has_api_key"] is True
    assert "local-optional-token" not in upd.text

    # Mocked Ollama success path
    with patch("navic_knowledge.master_tailor_ai._call_external_llm", return_value="Use a 3 mm shoulder tilt at the neckline."):
        ollama_ok = client.post(
            "/api/v1/assistant/ask",
            headers=headers_a,
            json={"question": "How to prevent shoulder slip?", "pattern_run_id": run_id},
        )
        assert ollama_ok.status_code == 200
        assert ollama_ok.json()["provider_used"] == "ollama"
        assert "3 mm shoulder tilt" in ollama_ok.json()["answer"]

    # Unreachable Ollama gracefully falls back to offline deterministic Master Tailor (never crashes!)
    with patch("navic_knowledge.master_tailor_ai._call_external_llm", side_effect=OSError("Connection refused")):
        ollama_fb = client.post(
            "/api/v1/assistant/ask",
            headers=headers_a,
            json={"question": "How much shrinkage for cotton?"},
        )
        assert ollama_fb.status_code == 200
        assert ollama_fb.json()["provider_used"] == "offline"
        assert ollama_fb.json()["fallback_notice"] is not None
        assert "shrink" in ollama_fb.json()["answer"].lower()
