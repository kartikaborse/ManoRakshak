"""
Lightweight smoke tests for ManoRakshak.AI consumer launch readiness.
Run with: python -m unittest tests/test_smoke.py
"""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "chatbot"))

os.environ.setdefault("ENABLE_SIH_FEATURES", "false")
os.environ.setdefault("SHOW_MOCK_THERAPISTS", "false")

import app as manorakshak_app  # noqa: E402


class ManoRakshakSmokeTests(unittest.TestCase):
    def setUp(self):
        manorakshak_app.app.config["TESTING"] = True
        self.client = manorakshak_app.app.test_client()

    def test_mood_scale_polarity(self):
        self.assertEqual(manorakshak_app._mood_number_to_name(1), "Anxious")
        self.assertEqual(manorakshak_app._mood_number_to_name(2), "Sad")
        self.assertEqual(manorakshak_app._mood_number_to_name(3), "Calm")
        self.assertEqual(manorakshak_app._mood_number_to_name(4), "Happy")
        self.assertEqual(manorakshak_app._mood_number_to_name(5), "Joyful")

    def test_sih_routes_disabled_by_default(self):
        for api_path in ("/api/admin/analytics", "/api/victim/profile", "/api/nhaa/ivrs-simulate"):
            res = self.client.get(api_path) if api_path != "/api/nhaa/ivrs-simulate" else self.client.post(api_path, json={})
            self.assertEqual(res.status_code, 404, f"Expected 404 for {api_path}")
        for page_path in ("/admin/dashboard", "/victim/dashboard"):
            res = self.client.get(page_path)
            self.assertEqual(res.status_code, 302, f"Expected redirect for {page_path}")

    def test_pwa_and_legal_routes(self):
        self.assertEqual(self.client.get("/manifest.json").status_code, 200)
        self.assertEqual(self.client.get("/sw.js").status_code, 200)
        self.assertEqual(self.client.get("/static/manokart-theme.css").status_code, 200)
        self.assertEqual(self.client.get("/static/manokart-nav.js").status_code, 200)
        self.assertEqual(self.client.get("/static/manokart_logo.png").status_code, 200)
        self.assertEqual(self.client.get("/.well-known/assetlinks.json").status_code, 200)
        self.assertEqual(self.client.get("/privacy").status_code, 200)
        self.assertEqual(self.client.get("/terms").status_code, 200)

    def test_unauthenticated_guards(self):
        self.assertEqual(self.client.get("/api/uploads/vault_1_123_secret.png").status_code, 401)
        self.assertEqual(self.client.get("/api/recap/weekly").status_code, 401)
        self.assertEqual(self.client.post("/api/profile/delete", json={"password": "x"}).status_code, 401)
        self.assertEqual(self.client.post("/api/assessments", json={"type": "GHQ12", "answers": [0] * 12}).status_code, 401)

    def test_hub_hides_sih_links_when_disabled(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 999
            sess["role"] = "user"
        html = self.client.get("/").get_data(as_text=True)
        self.assertIn("ManoKart", html)
        self.assertNotIn("ManoRakshak", html)
        self.assertNotIn("MoSJE Hub", html)
        self.assertNotIn("victim-case-banner", html)
        self.assertIn("Your 7-Day Wellness Recap", html)
        self.assertIn("/privacy", html)

    def test_profile_hides_atrocity_fields_when_disabled(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 999
            sess["role"] = "user"
        html = self.client.get("/profile").get_data(as_text=True)
        self.assertNotIn("Atrocity Category", html)
        self.assertNotIn("p-case-number", html)

    def test_therapists_page_shows_helplines_without_real_therapists(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 999
            sess["role"] = "user"
        html = self.client.get("/therapists").get_data(as_text=True)
        self.assertIn("14416", html)
        self.assertIn("waitlist-form", html)
        self.assertIn("apply-form", html)

    def test_therapist_apply_validation(self):
        res = self.client.post("/api/therapists/apply", json={"full_name": ""})
        self.assertEqual(res.status_code, 400)

    def test_google_oauth_routes(self):
        res = self.client.get("/api/auth/google/status")
        self.assertEqual(res.status_code, 200)
        self.assertIn("enabled", res.get_json())
        start = self.client.get("/auth/google")
        self.assertEqual(start.status_code, 302)


if __name__ == "__main__":
    unittest.main()
