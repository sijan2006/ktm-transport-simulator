import json
import random
from models.stop import Stop
from models.route import Route
from models.vehicle import Vehicle


class TransportNetwork:
    def __init__(self):
        self.stops = {}
        self.routes = {}
        self.vehicles = []

    # =================================================
    # VEHICLE MANAGEMENT
    # =================================================

    def add_vehicle(self, vehicle):
        self.vehicles.append(vehicle)

    def get_all_vehicles(self):
        return self.vehicles

    # =================================================
    # LOADING DATA
    # =================================================

    def load_stops(self, filepath: str):
        with open(filepath, "r") as f:
            data = json.load(f)

        for stop_data in data:
            stop = Stop(
                name=stop_data["name"],
                x=stop_data["x"],
                y=stop_data["y"],
                congestion_factor=stop_data.get("congestion_factor", 1.0)
            )
            self.stops[stop.name] = stop

    def load_routes(self, filepath: str):
        with open(filepath, "r") as f:
            data = json.load(f)

        for route_data in data:
            route = Route(
                route_id=route_data["id"],
                route_type=route_data["type"]
            )

            for stop_info in route_data["stops"]:
                stop_name = stop_info["name"]
                distance = stop_info.get("distance_to_next")

                stop = self.stops.get(stop_name)
                if stop is None:
                    raise ValueError(f"Stop '{stop_name}' not found in stops.json")

                route.add_stop(stop, distance)

            self.routes[route.route_id] = route

    # =================================================
    # ACCESSORS
    # =================================================

    def get_stop(self, name: str):
        return self.stops.get(name)

    def get_route(self, route_id: str):
        return self.routes.get(route_id)

    # =================================================
    # VEHICLE SPAWNING 
    # =================================================

    def spawn_vehicles_evenly(self, route_id, count):
        route = self.get_route(route_id)
        if not route:
            raise ValueError(f"Route {route_id} not found")

        total_length = route.total_length()

        for i in range(count):

            # Randomly assign vehicle type
            vehicle_type = random.choice(["bus", "microbus"])

            # Different realistic speed ranges
            if vehicle_type == "bus":
                speed_range = (3, 6)     # slower
            else:
                speed_range = (5, 9)    # slightly faster

            base_speed = random.uniform(*speed_range)

            vehicle = Vehicle(
                vehicle_id=f"{route_id}_V{i+1}",
                route=route,
                vehicle_type=vehicle_type,
                base_speed=base_speed
            )

            # Even spacing
            target_distance = (i / count) * total_length

            cumulative = 0.0
            for seg_index, seg_length in enumerate(route.distances):
                if cumulative + seg_length >= target_distance:
                    vehicle.current_segment_index = seg_index
                    if seg_length > 0:
                        vehicle.progress = (target_distance - cumulative) / seg_length
                    else:
                        vehicle.progress = 0.0
                    break
                cumulative += seg_length

            self.add_vehicle(vehicle)

    # =================================================

    def __repr__(self):
        return (
            f"TransportNetwork("
            f"Stops={len(self.stops)}, "
            f"Routes={len(self.routes)}, "
            f"Vehicles={len(self.vehicles)})"
        )