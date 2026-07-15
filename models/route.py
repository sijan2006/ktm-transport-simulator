

class Route:
    def __init__(self, route_id: str, route_type: str):
        self.route_id = route_id
        self.route_type = route_type  

        # Ordered list of Stop objects
        self.stops = []

        # Distances between stops (km)
        # distance[i] = distance from stops[i] to stops[i+1]
        self.distances = []

    def add_stop(self, stop, distance_to_next=  None):
        self.stops.append(stop)
        if distance_to_next is not None:
            self.distances.append(distance_to_next)

        # Register route inside stop
        stop.add_route(self)

    def get_stop_index(self, stop_name: str):
        for i, stop in enumerate(self.stops):
            if stop.name == stop_name:
                return i
        return None

    def __repr__(self):
        return f"Route({self.route_id})"
    def total_length(self):
        return sum(self.distances)