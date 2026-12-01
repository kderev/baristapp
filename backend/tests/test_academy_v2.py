"""Comprehensive tests for Coffee Academy v2: 6-level curriculum (40 lessons),
quiz grading & spaced repetition, level final exams & internal completion certificates,
connected hands-on extraction missions, gamification XP, and equipment-aware AI-free coach.
"""

from __future__ import annotations


def test_academy_six_levels_exams_missions_and_equipment_coach(auth_client) -> None:
    c, csrf = auth_client
    h = {"X-CSRF-Token": csrf}

    # 1. Verify complete 6-level curriculum (40 lessons, 6 levels, 6 connected missions)
    ov = c.get("/api/v1/academy/overview").json()
    assert ov["total_lessons"] == 40
    assert len(ov["levels"]) == 6
    assert len(ov["missions"]) == 6
    assert ov["rank"]["total_xp"] == 0

    # 2. Submit lesson quiz (wrong first -> tracked in weak_concepts & review queue, then pass -> XP + SM-2 scheduled)
    wrong = c.post(
        "/api/v1/academy/lessons/l1-coffee-history/submit-quiz",
        json={"answers": [0, 0]},
        headers=h,
    )
    assert wrong.status_code == 200
    assert wrong.json()["passed"] is False
    assert len(wrong.json()["weak_concepts"]) == 2

    ov_weak = c.get("/api/v1/academy/overview").json()
    assert any(r["slug"] == "l1-coffee-history" for r in ov_weak["due_reviews"])

    passed = c.post(
        "/api/v1/academy/lessons/l1-coffee-history/submit-quiz",
        json={"answers": [1, 1]},
        headers=h,
    )
    assert passed.status_code == 200
    assert passed.json()["passed"] is True
    assert passed.json()["xp_earned"] == 50
    assert passed.json()["next_review_at"] is not None

    # 3. Take Level 1 Final Exam -> pass & earn internal certificate with non-professional disclaimer
    exam_get = c.get("/api/v1/academy/levels/1/exam")
    assert exam_get.status_code == 200
    assert len(exam_get.json()["questions"]) == 4

    exam_res = c.post(
        "/api/v1/academy/levels/1/exam",
        json={"answers": [1, 0, 1, 0]},
        headers=h,
    )
    assert exam_res.status_code == 200
    exam_data = exam_res.json()
    assert exam_data["passed"] is True
    assert exam_data["certificate_code"].startswith("BA-L1-")
    assert "professionnelle" in exam_data["certificate_disclaimer"].lower() or "professional" in exam_data["certificate_disclaimer"].lower()

    # 4. Connected Hands-On Mission ("mission-grind-trio" requires 3 real extractions)
    start = c.post("/api/v1/academy/exercises/mission-grind-trio/start", headers=h)
    assert start.status_code == 201
    session_id = start.json()["id"]

    # Completing before logging 3 extractions must fail cleanly with 400
    early = c.post(
        f"/api/v1/academy/exercises/sessions/{session_id}/complete",
        json={"user_reflection": "Too early"},
        headers=h,
    )
    assert early.status_code == 400

    # Register user's real gear (De'Longhi La Specialista Arte + Kingrinder K2)
    machine = c.post(
        "/api/v1/equipment/machines",
        json={"brand": "De'Longhi", "model": "La Specialista Arte EC9155", "is_default": True},
        headers=h,
    ).json()
    grinder = c.post(
        "/api/v1/equipment/grinders",
        json={"brand": "Kingrinder", "model": "K2", "adjustment_unit": "clics", "is_default": True},
        headers=h,
    ).json()

    # Log 3 real extractions linked directly to the mission (reusing BaristApp's journal!)
    for grind, dur, rating in (("46", 19.0, 6.5), ("43", 27.0, 8.8), ("40", 38.0, 7.2)):
        ext = c.post(
            "/api/v1/extractions",
            json={
                "machine_id": machine["id"],
                "grinder_id": grinder["id"],
                "method": "espresso",
                "grind_setting": grind,
                "dose_g": 16.0,
                "yield_g": 32.0,
                "duration_s": dur,
                "academy_exercise_id": "mission-grind-trio",
                "tasting": {"overall_rating": rating},
            },
            headers=h,
        )
        assert ext.status_code == 201

    # Now validate mission -> automatic comparative analysis + XP
    done = c.post(
        f"/api/v1/academy/exercises/sessions/{session_id}/complete",
        json={"user_reflection": "43 clics a donné la tasse la plus équilibrée."},
        headers=h,
    )
    assert done.status_code == 200
    done_data = done.json()
    assert done_data["status"] == "completed"
    assert done_data["analysis"]["count"] == 3
    assert done_data["analysis"]["avg_rating"] is not None
    assert done_data["xp_earned"] == 100

    # 5. Optional weekly goal setting
    goal_upd = c.patch("/api/v1/academy/settings", json={"weekly_goal_lessons": 3}, headers=h)
    assert goal_upd.status_code == 200
    assert goal_upd.json()["weekly_goal_lessons"] == 3

    # 6. Pedagogical Coach (AI-free mode) adapts directly to De'Longhi La Specialista Arte & Kingrinder K2
    coach_res = c.post(
        "/api/v1/academy/coach",
        json={"mode": "custom_exercise", "lesson_slug": "l2-grinder-grind"},
        headers=h,
    )
    assert coach_res.status_code == 200
    coach_data = coach_res.json()
    assert coach_data["used_ai"] is False
    assert "Specialista Arte" in coach_data["reply"]
    assert "Kingrinder K2" in coach_data["reply"]

    # 7. Dashboard Today reflects real Budget, Passport & Academy summaries
    today = c.get("/api/v1/dashboard/today").json()
    assert today["budget_summary"] is not None
    assert today["passport_summary"]["total_countries"] == 25
    assert today["academy_summary"]["completed_lessons"] == 1
    assert today["academy_summary"]["total_xp"] == 270  # 50 lesson + 120 exam + 100 mission
