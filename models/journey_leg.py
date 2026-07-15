class JourneyLeg:
    def __init__(
        self,
        route_id,
        vehicle_id,
        start_stop,
        end_stop,
        wait_time,
        travel_time
    ):
        self.route_id = route_id
        self.vehicle_id = vehicle_id
        self.start_stop = start_stop
        self.end_stop = end_stop
        self.wait_time = wait_time
        self.travel_time = travel_time

    @property
    def total_time(self):
        return self.wait_time + self.travel_time

    def __repr__(self):
        return (
            f"JourneyLeg("
            f"route={self.route_id}, "
            f"vehicle={self.vehicle_id}, "
            f"{self.start_stop} → {self.end_stop}, "
            f"wait={self.wait_time:.2f}, "
            f"travel={self.travel_time:.2f})"
        )