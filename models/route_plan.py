class RoutePlan:
    def __init__(self, source_stop, destination_stop):
        self.source_stop = source_stop
        self.destination_stop = destination_stop
        self.legs = []  # list of JourneyLeg objects

    def add_leg(self, leg):
        self.legs.append(leg)

    @property
    def total_time(self):
        return sum(leg.total_time for leg in self.legs)

    @property
    def number_of_transfers(self):
        return max(0, len(self.legs) - 1)

    def __repr__(self):
        summary = (
            f"RoutePlan({self.source_stop} → {self.destination_stop}, "
            f"Total={self.total_time:.2f} mins, "
            f"Transfers={self.number_of_transfers})\n"
        )

        for i, leg in enumerate(self.legs, start=1):
            summary += f"  Leg {i}: {leg}\n"

        return summary