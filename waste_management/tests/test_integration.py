import unittest
from waste_management import bin_manager
from waste_management import route_manager

class TestIntegration(unittest.TestCase):

    def setUp(self):
        """Set up a clean state before each test."""
        # Directly clear the in-memory stores in the managers
        bin_manager._bins.clear()
        route_manager._routes.clear()

    def test_route_completion_empties_bins(self):
        """
        Test the full workflow:
        1. Create and fill bins.
        2. Generate a route for the full bins.
        3. Complete the route.
        4. Verify that the collected bins are now empty.
        """
        # 1. Create and fill bins
        bin1 = bin_manager.add_bin("INT_BIN_01", {"lat": 50.0, "lon": 50.0}, 100.0)
        bin2 = bin_manager.add_bin("INT_BIN_02", {"lat": 51.0, "lon": 51.0}, 100.0)
        
        # Make the bins full
        bin_manager.update_bin_from_sensor_data(bin1.bin_id, 95.0)
        bin_manager.update_bin_from_sensor_data(bin2.bin_id, 90.0)
        
        self.assertEqual(bin_manager.get_bin(bin1.bin_id).status, 'FULL')
        self.assertEqual(bin_manager.get_bin(bin2.bin_id).status, 'FULL')

        # 2. Generate a route
        route = route_manager.generate_route("TRUCK_INT_1")
        self.assertIsNotNone(route)
        self.assertEqual(len(route.bin_ids_to_collect), 2)
        self.assertIn(bin1.bin_id, route.bin_ids_to_collect)
        self.assertIn(bin2.bin_id, route.bin_ids_to_collect)

        # 3. Complete the route
        route_manager.update_route_status(route.route_id, 'COMPLETED')
        
        # 4. Verify that the collected bins are now empty
        updated_bin1 = bin_manager.get_bin(bin1.bin_id)
        updated_bin2 = bin_manager.get_bin(bin2.bin_id)
        
        self.assertEqual(updated_bin1.status, 'EMPTY')
        self.assertEqual(updated_bin1.current_fill_level_gallons, 0.0)
        
        self.assertEqual(updated_bin2.status, 'EMPTY')
        self.assertEqual(updated_bin2.current_fill_level_gallons, 0.0)

        # Verify that generating a new route now finds no full bins
        new_route = route_manager.generate_route("TRUCK_INT_2")
        self.assertIsNone(new_route)

if __name__ == '__main__':
    unittest.main()