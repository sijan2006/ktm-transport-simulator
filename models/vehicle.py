import random


class Vehicle:
    def __init__(self, vehicle_id: str, route, vehicle_type: str, base_speed: float):
        self.vehicle_id = vehicle_id
        self.route = route
        self.vehicle_type = vehicle_type  # "bus" or "microbus"
        self.base_speed = base_speed  # km per hour

        self.current_segment_index = 0
        self.progress = 0.0
        self.direction = 1  # for linear routes

        self.dwell_timer = 0  # simulated minutes remaining at stop

    # =================================================
    # MOVEMENT WITH REALISM
    # =================================================

    def move_one_tick(self, peak_multiplier: float = 1.0):

        # If vehicle is dwelling at stop → countdown
        if self.dwell_timer > 0:
            self.dwell_timer -= 1
            return

        route = self.route
        stops = route.stops
        n = len(stops)

        if n < 2:
            return

        # Slight random fluctuation
        fluctuation = random.uniform(0.95, 1.05)

        type_modifier = 1.15 if self.vehicle_type == "microbus" else 1.0

        # Determine start and end stop of current segment
        start_stop = stops[self.current_segment_index]

        if route.route_type == "circular":
            end_index = (self.current_segment_index + 1) % n
        else:
            end_index = self.current_segment_index + 1
            if end_index >= n:
                end_index = n - 1

        end_stop = stops[end_index]

        # Apply stop-level congestion
        congestion_modifier = min(
            start_stop.congestion_factor,
            end_stop.congestion_factor
        )

        effective_speed = (
            self.base_speed *
            type_modifier *
            peak_multiplier *
            congestion_modifier *
            fluctuation
        )

        if effective_speed <= 0:
            return

        segment_distance = route.distances[self.current_segment_index]
        if segment_distance == 0:
            return

        distance_per_tick = effective_speed / 60.0  # km per simulated minute
        progress_increment = distance_per_tick / segment_distance

        self.progress += progress_increment

        # Handle segment completion safely
        while self.progress >= 1.0:
            self.progress -= 1.0
            self._advance_segment()

    # =================================================
    # ADVANCE SEGMENT + DWELL TIME
    # =================================================

    def _advance_segment(self):
        route = self.route
        stops = route.stops
        n = len(stops)

        # Move to next segment
        if route.route_type == "circular":
            self.current_segment_index = (self.current_segment_index + 1) % n
        else:
            self.current_segment_index += self.direction
            if self.current_segment_index >= n - 1:
                self.direction = -1
                self.current_segment_index = n - 2
            elif self.current_segment_index < 0:
                self.direction = 1
                self.current_segment_index = 0

        # Apply dwell time at new stop
        stop = stops[self.current_segment_index]

        if stop.congestion_factor < 0.8:
            # Major hub
            base_dwell = random.randint(3, 6)
        elif stop.congestion_factor < 1.0:
            # Moderate congestion
            base_dwell = random.randint(2, 4)
        else:
            # Regular stop
            base_dwell = random.randint(1, 2)
        if random.random()<0.7:
            base_dwell+=1
        
        self.dwell_timer=base_dwell

    # =================================================
    # POSITION HELPERS
    # =================================================

    def current_stop_names(self):
        route = self.route
        stops = route.stops
        n = len(stops)

        start = stops[self.current_segment_index].name

        if route.route_type == "circular":
            end = stops[(self.current_segment_index + 1) % n].name
        else:
            next_index = self.current_segment_index + 1
            if next_index >= n:
                next_index = n - 1
            end = stops[next_index].name

        return start, end

    # =================================================
    # SAFE ETA ESTIMATION
    # =================================================

    def estimate_time_to_stop(self, target_stop_name, peak_multiplier=1.0):
        route = self.route
        stops = route.stops
        n = len(stops)

        stop_indices = {stop.name: i for i, stop in enumerate(stops)}
        if target_stop_name not in stop_indices:
            return None

        target_index = stop_indices[target_stop_name]

        type_modifier = 1.15 if self.vehicle_type == "microbus" else 1.0
        effective_speed = self.base_speed * type_modifier * peak_multiplier

        if effective_speed <= 0:
            return None

        total_time = 0.0
        current_index = self.current_segment_index
        progress = self.progress
        direction = self.direction

        if stops[current_index].name == target_stop_name and progress == 0:
            return 0.0

        steps = 0
        max_steps = n * 2

        while steps < max_steps:

            segment_distance = route.distances[current_index]
            remaining_distance = segment_distance * (1 - progress)
            time_for_segment = (remaining_distance / effective_speed) * 60.0
            total_time += time_for_segment

            progress = 0.0

            if route.route_type == "circular":
                current_index = (current_index + 1) % n
            else:
                current_index += direction
                if current_index >= n - 1:
                    direction = -1
                    current_index = n - 2
                elif current_index < 0:
                    direction = 1
                    current_index = 0

            if stops[current_index].name == target_stop_name:
                return total_time

            steps += 1

        return None

    # =================================================

    def __repr__(self):
        return f"Vehicle({self.vehicle_id}, Route={self.route.route_id})"