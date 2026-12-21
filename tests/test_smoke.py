import unittest
from elevator_sim.simulation import Simulation

class SmokeTests(unittest.TestCase):
    def test_manual_trip_completes(self):
        sim = Simulation(seed=1)
        p = sim.add_passenger(0, 3)
        sim.run(seconds=40, generate=False)
        self.assertIsNotNone(p.pickup_time)
        self.assertIsNotNone(p.dropoff_time)
        self.assertEqual(p.assigned_elevator in (0, 1), True)

    def test_invalid_trip_rejected(self):
        sim = Simulation()
        with self.assertRaises(ValueError):
            sim.add_passenger(3, 3)

if __name__ == "__main__":
    unittest.main()
