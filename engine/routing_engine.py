from models.journey_leg import JourneyLeg
from models.route_plan import RoutePlan


class RoutingEngine:
    def __init__(self, network, simulation_engine):
        self.network = network
        self.simulation = simulation_engine


    def find_best_route(self, source_name, destination_name):
        direct = self._find_direct_route(source_name, destination_name)
        transfer = self._find_transfer_route(source_name, destination_name)

        if direct and transfer:
            return direct if direct.total_time <= transfer.total_time else transfer

        return direct or transfer

    # =================================================
    # DIRECT ROUTE
    # =================================================

    def _find_direct_route(self, source_name, destination_name):
        source_stop = self.network.get_stop(source_name)
        destination_stop = self.network.get_stop(destination_name)

        if not source_stop or not destination_stop:
            return None

        peak_multiplier = self.simulation.get_peak_multiplier()
        best_plan = None

        for route in source_stop.routes:
            if route not in destination_stop.routes:
                continue

            vehicles = [
                v for v in self.network.get_all_vehicles()
                if v.route == route
            ]

            vehicles_with_eta = []
            for v in vehicles:
                eta = v.estimate_time_to_stop(source_name, peak_multiplier)
                if eta is not None:
                    vehicles_with_eta.append((v, eta))

            vehicles_with_eta.sort(key=lambda x: x[1])
            vehicles_with_eta = vehicles_with_eta[:2]

            for vehicle, wait_time in vehicles_with_eta:
                travel_time = self._estimate_travel_time_from_stop(
                    vehicle,
                    source_name,
                    destination_name,
                    peak_multiplier
                )

                if travel_time is None:
                    continue

                plan = RoutePlan(source_name, destination_name)

                leg = JourneyLeg(
                    route_id=route.route_id,
                    vehicle_id=vehicle.vehicle_id,
                    start_stop=source_name,
                    end_stop=destination_name,
                    wait_time=wait_time,
                    travel_time=travel_time
                )

                plan.add_leg(leg)

                if best_plan is None or plan.total_time < best_plan.total_time:
                    best_plan = plan

        return best_plan

    # =================================================
    # TRANSFER ROUTE
    # =================================================

    def _find_transfer_route(self, source_name, destination_name):
        source_stop = self.network.get_stop(source_name)
        destination_stop = self.network.get_stop(destination_name)

        if not source_stop or not destination_stop:
            return None

        peak_multiplier = self.simulation.get_peak_multiplier()
        best_plan = None

        for route1 in source_stop.routes:
            for transfer_stop in route1.stops:

                transfer_name = transfer_stop.name
                if transfer_name == source_name:
                    continue

                for route2 in transfer_stop.routes:
                    if route2 == route1:
                        continue

                    if route2 not in destination_stop.routes:
                        continue

                    vehicles_r1 = [
                        v for v in self.network.get_all_vehicles()
                        if v.route == route1
                    ]

                    vehicles_r1_eta = []
                    for v1 in vehicles_r1:
                        eta1 = v1.estimate_time_to_stop(source_name, peak_multiplier)
                        if eta1 is not None:
                            vehicles_r1_eta.append((v1, eta1))

                    vehicles_r1_eta.sort(key=lambda x: x[1])
                    vehicles_r1_eta = vehicles_r1_eta[:2]

                    for v1, wait1 in vehicles_r1_eta:
                        travel1 = self._estimate_travel_time_from_stop(
                            v1,
                            source_name,
                            transfer_name,
                            peak_multiplier
                        )

                        if travel1 is None:
                            continue

                        arrival_time_at_transfer = wait1 + travel1

                        vehicles_r2 = [
                            v for v in self.network.get_all_vehicles()
                            if v.route == route2
                        ]

                        vehicles_r2_eta = []
                        for v2 in vehicles_r2:
                            eta2 = v2.estimate_time_to_stop(transfer_name, peak_multiplier)
                            if eta2 is not None and eta2 >= arrival_time_at_transfer:
                                vehicles_r2_eta.append((v2, eta2))

                        vehicles_r2_eta.sort(key=lambda x: x[1])
                        vehicles_r2_eta = vehicles_r2_eta[:2]

                        for v2, arrival2 in vehicles_r2_eta:
                            wait2 = arrival2 - arrival_time_at_transfer

                            travel2 = self._estimate_travel_time_from_stop(
                                v2,
                                transfer_name,
                                destination_name,
                                peak_multiplier
                            )

                            if travel2 is None:
                                continue

                            plan = RoutePlan(source_name, destination_name)

                            leg1 = JourneyLeg(
                                route_id=route1.route_id,
                                vehicle_id=v1.vehicle_id,
                                start_stop=source_name,
                                end_stop=transfer_name,
                                wait_time=wait1,
                                travel_time=travel1
                            )

                            leg2 = JourneyLeg(
                                route_id=route2.route_id,
                                vehicle_id=v2.vehicle_id,
                                start_stop=transfer_name,
                                end_stop=destination_name,
                                wait_time=wait2,
                                travel_time=travel2
                            )

                            plan.add_leg(leg1)
                            plan.add_leg(leg2)

                            if best_plan is None or plan.total_time < best_plan.total_time:
                                best_plan = plan

        return best_plan

    # =================================================
    # DISTANCE CALCULATION (SAFE)
    # =================================================

    def _estimate_travel_time_from_stop(self, vehicle, start_stop, end_stop, peak_multiplier):
        route = vehicle.route
        stops = route.stops

        stop_indices = {stop.name: i for i, stop in enumerate(stops)}
        if start_stop not in stop_indices or end_stop not in stop_indices:
            return None

        start_index = stop_indices[start_stop]
        end_index = stop_indices[end_stop]

        if start_index == end_index:
            return 0.0

        type_modifier = 1.15 if vehicle.vehicle_type == "microbus" else 1.0
        effective_speed = vehicle.base_speed * type_modifier * peak_multiplier

        if effective_speed <= 0:
            return None

        total_distance = 0.0

        # ----------------------------
        # CIRCULAR ROUTE 
        # ----------------------------
        if route.route_type == "circular":
            n = len(stops)

            # Forward distance
            forward_distance = 0.0
            i = start_index
            steps = 0
            while i != end_index and steps < n:
                forward_distance += route.distances[i]
                i = (i + 1) % n
                steps += 1

            # Backward distance
            backward_distance = 0.0
            i = start_index
            steps = 0
            while i != end_index and steps < n:
                prev_index = (i - 1) % n
                backward_distance += route.distances[prev_index]
                i = prev_index
                steps += 1

            total_distance = min(forward_distance, backward_distance)

        # ----------------------------
        # LINEAR ROUTE
        # ----------------------------
        else:
            if start_index < end_index:
                for i in range(start_index, end_index):
                    total_distance += route.distances[i]
            else:
                for i in range(end_index, start_index):
                    total_distance += route.distances[i]

        return (total_distance / effective_speed) * 60.0