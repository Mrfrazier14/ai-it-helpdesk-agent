import unittest

from fastapi.testclient import TestClient

from app import app


class TriageTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_security_takes_precedence_over_outlook_and_identity(self):
        response = self.client.post("/triage", json={
            "title": "Possible phishing in Outlook",
            "description": "The link asks me to sign in.",
        })
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["category"], "security")
        self.assertEqual(result["priority"], "P2")
        self.assertEqual(result["matched_terms"], ["phishing"])

    def test_organization_impact_and_normalized_terms(self):
        result = self.client.post("/triage", json={
            "title": "WI-FI outage",
            "description": "All locations report the same issue.",
            "impact": "organization",
        }).json()
        self.assertEqual(result["queue"], "Network Operations")
        self.assertEqual(result["priority"], "P1")

    def test_unknown_report_goes_to_service_desk(self):
        result = self.client.post("/triage", json={
            "title": "Mapping issue",
            "description": "The vendors list is stale.",
        }).json()
        self.assertEqual(result["category"], "general")
        self.assertEqual(result["matched_terms"], [])

    def test_invalid_fields_return_validation_errors(self):
        blank = self.client.post("/triage", json={"title": "  ", "description": "Sample"})
        unknown_impact = self.client.post("/triage", json={
            "title": "Example", "description": "Sample", "impact": "urgent",
        })
        self.assertEqual(blank.status_code, 422)
        self.assertEqual(unknown_impact.status_code, 422)
