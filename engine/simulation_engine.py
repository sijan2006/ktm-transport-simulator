# engine/simulation_engine.py

class SimulationEngine:
    def __init__(self, network):
        self.network = network
        self.current_minute = 0  # simulated minutes (0–1440 cycle)

    def is_peak_hour(self):
        """
        Peak windows:
        8:00–10:00  (480–600)
        16:00–18:30 (960–1110)
        """
        minute_of_day = self.current_minute % 1440

        if 480 <= minute_of_day <= 600:
            return True
        if 960 <= minute_of_day <= 1110:
            return True

        return False

    def get_peak_multiplier(self):
        minute_of_day=self.current_minute%1440
        
        if 480 <= minute_of_day <=600:
            return 0.6
        if 960 <= minute_of_day <=1110:
            return 0.5
        return 1

    def tick(self):
        """
        Advance simulation by 1 minute.
        """
        peak_multiplier = self.get_peak_multiplier()

        # Update all vehicles
        for vehicle in self.network.get_all_vehicles():
            vehicle.move_one_tick(peak_multiplier=peak_multiplier)

        self.current_minute += 1

    def get_current_time_str(self):
        minute_of_day = self.current_minute % 1440
        hour = minute_of_day // 60
        minute = minute_of_day % 60
        return f"{hour:02d}:{minute:02d}"