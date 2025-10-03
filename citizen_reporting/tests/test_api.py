import unittest

from citizen_reporting import manager
from citizen_reporting.api import create_app


class TestCitizenReportingAPI(unittest.TestCase):
    def setUp(self):
        manager.clear_reports()
        app = create_app()
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def tearDown(self):
        manager.clear_reports()

    def test_create_and_fetch_report_via_api(self):
        response = self.client.post(
            "/citizen/reports",
            json={
                "report_id": "api-1",
                "reporter_name": "Jordan",
                "category": "Lighting",
                "description": "Streetlight flickering",
                "location": {"lat": 50.0, "lon": 8.0},
            },
        )
        self.assertEqual(response.status_code, 201)

        get_response = self.client.get("/citizen/reports/api-1")
        self.assertEqual(get_response.status_code, 200)
        self.assertEqual(get_response.get_json()["report_id"], "api-1")

    def test_update_status_and_assignment_via_api(self):
        manager.create_report(
            reporter_name="Jamie",
            category="Road",
            description="Pothole",
            location={"lat": 40.0, "lon": -74.0},
            report_id="api-2",
        )

        status_response = self.client.put(
            "/citizen/reports/api-2/status",
            json={"status": "IN_PROGRESS"},
        )
        self.assertEqual(status_response.status_code, 200)
        self.assertEqual(status_response.get_json()["status"], "IN_PROGRESS")

        assign_response = self.client.put(
            "/citizen/reports/api-2/assign",
            json={"department": "Roadworks"},
        )
        self.assertEqual(assign_response.status_code, 200)
        self.assertEqual(assign_response.get_json()["assigned_department"], "Roadworks")

    def test_list_reports_filtering(self):
        manager.create_report(
            reporter_name="Jamie",
            category="Road",
            description="Pothole",
            location={"lat": 40.0, "lon": -74.0},
            report_id="list-1",
        )
        manager.create_report(
            reporter_name="Riley",
            category="Waste",
            description="Overflowing bin",
            location={"lat": 41.0, "lon": -75.0},
            report_id="list-2",
        )

        manager.update_report_status("list-2", "RESOLVED")

        response = self.client.get("/citizen/reports?status=RESOLVED")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(len(payload), 1)
        self.assertEqual(payload[0]["report_id"], "list-2")


if __name__ == "__main__":
    unittest.main()
