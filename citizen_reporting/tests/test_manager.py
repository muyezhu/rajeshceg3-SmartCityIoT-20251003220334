import unittest

from citizen_reporting import manager


class TestCitizenReportManager(unittest.TestCase):
    def setUp(self):
        manager.clear_reports()

    def tearDown(self):
        manager.clear_reports()

    def test_create_and_retrieve_report(self):
        report = manager.create_report(
            reporter_name="Alex",
            category="Road",
            description="Pothole on Main St",
            location={"lat": 10.0, "lon": 20.0},
            report_id="report-1",
        )

        retrieved = manager.get_report("report-1")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.report_id, report.report_id)

    def test_list_reports_filters(self):
        manager.create_report(
            reporter_name="Alex",
            category="Road",
            description="Pothole",
            location={"lat": 1.0, "lon": 1.0},
            report_id="road-1",
        )
        manager.create_report(
            reporter_name="Sam",
            category="Lighting",
            description="Broken streetlight",
            location={"lat": 2.0, "lon": 2.0},
            report_id="light-1",
        )

        manager.update_report_status("light-1", "IN_PROGRESS")

        self.assertEqual(len(manager.list_reports()), 2)
        self.assertEqual(len(manager.list_reports(status="IN_PROGRESS")), 1)
        self.assertEqual(len(manager.list_reports(category="Road")), 1)

    def test_assign_and_attachments(self):
        report = manager.create_report(
            reporter_name="Taylor",
            category="Waste",
            description="Overflowing bin",
            location={"lat": 3.0, "lon": 3.0},
            report_id="waste-1",
        )

        manager.assign_report("waste-1", "Sanitation")
        manager.add_attachment("waste-1", "photo_123.jpg")

        updated = manager.get_report("waste-1")
        self.assertEqual(updated.assigned_department, "Sanitation")
        self.assertIn("photo_123.jpg", updated.attachments)


if __name__ == "__main__":
    unittest.main()
