import tkinter as tk
from tkinter import ttk
from engine.routing_engine import RoutingEngine


class TransportApp:
    def __init__(self, network, simulation_engine):
        self.network = network
        self.simulation = simulation_engine
        self.routing = RoutingEngine(network, simulation_engine)

        self.simulation_running = True

        self.root = tk.Tk()
        self.root.title("KTM Transport Simulator")
        self.root.geometry("1200x800")

        # Layout
        self.left_frame = tk.Frame(self.root)
        self.left_frame.pack(side="left", fill="both", expand=True)

        self.right_frame = tk.Frame(self.root, width=320, bg="#e6e6e6")
        self.right_frame.pack(side="right", fill="y")

        # Canvas
        self.canvas = tk.Canvas(self.left_frame, width=1000, height=800, bg="white")
        self.canvas.pack(fill="both", expand=True)

        self.vehicle_drawings = {}
        self.route_lines = {}
        self.stop_circles = {}

        self._draw_routes()
        self._draw_stops()
        self._draw_vehicles()
        self._build_control_panel()

        self._update()

    # =================================================
    # CONTROL PANEL
    # =================================================

    def _build_control_panel(self):
        # Title
        tk.Label(
            self.right_frame,
            text="Route Planner",
            font=("Helvetica", 16, "bold"),
            bg="#e6e6e6",
            fg="#222222"
        ).pack(pady=15)

        # Clock
        self.time_label = tk.Label(
            self.right_frame,
            text="Time: 00:00",
            font=("Helvetica", 12, "bold"),
            bg="#e6e6e6",
            fg="#222222"
        )
        self.time_label.pack(pady=5)

        self.peak_label = tk.Label(
            self.right_frame,
            text="OFF PEAK",
            font=("Helvetica", 10),
            bg="#e6e6e6",
            fg="green"
        )
        self.peak_label.pack(pady=5)

        # Pause button
        tk.Button(
            self.right_frame,
            text="Pause / Resume",
            command=self._toggle_simulation
        ).pack(pady=10)

        # Source
        tk.Label(self.right_frame, text="Source:",
                 bg="#e6e6e6",fg="green").pack(anchor="w", padx=15)

        self.source_combo = ttk.Combobox(
            self.right_frame,
            values=sorted(self.network.stops.keys())
        )
        self.source_combo.pack(padx=15, pady=5, fill="x")

        # Destination
        tk.Label(self.right_frame, text="Destination:",
                 bg="#e6e6e6",fg="green").pack(anchor="w", padx=15, pady=(10, 0))

        self.dest_combo = ttk.Combobox(
            self.right_frame,
            values=sorted(self.network.stops.keys())
        )
        self.dest_combo.pack(padx=15, pady=5, fill="x")

        # Button
        tk.Button(
            self.right_frame,
            text="Find Route",
            command=self._on_find_route
        ).pack(pady=15)

        # Result box
        self.result_text = tk.Text(
            self.right_frame,
            height=18,
            wrap="word"
        )
        self.result_text.pack(padx=15, pady=10, fill="both", expand=True)

        # Legend
        legend_frame = tk.Frame(self.right_frame, bg="#e6e6e6")
        legend_frame.pack(pady=(15, 5), fill="x")

        tk.Label(
            legend_frame,
            text="Legend",
            font=("Helvetica", 13, "bold"),
            bg="#e6e6e6",
            fg="#222222"
        ).pack(anchor="w", padx=15)

        tk.Label(
            legend_frame,
            text="■ Bus (Red)",
            font=("Helvetica", 10),
            fg="red",
            bg="#e6e6e6"
        ).pack(anchor="w", padx=20)

        tk.Label(
            legend_frame,
            text="■ Microbus (Green)",
            font=("Helvetica", 10),
            fg="green",
            bg="#e6e6e6"
        ).pack(anchor="w", padx=20)

        tk.Label(
            legend_frame,
            text="■ Red Stop = Heavy Congestion",
            font=("Helvetica", 10),
            fg="#ff4d4d",
            bg="#e6e6e6"
        ).pack(anchor="w", padx=20)

    # =================================================
    # ROUTING
    # =================================================

    def _on_find_route(self):
        source = self.source_combo.get()
        destination = self.dest_combo.get()

        if not source or not destination:
            return

        self._reset_highlights()

        plan = self.routing.find_best_route(source, destination)

        self.result_text.delete("1.0", tk.END)

        if not plan:
            self.result_text.insert(tk.END, "No route found.")
            return

        self._display_route_plan(plan)
        self._highlight_plan(plan)

    def _display_route_plan(self, plan):
        self.result_text.insert(tk.END, "=== ROUTE SUMMARY ===\n", "header")
        self.result_text.insert(
            tk.END,
            f"From: {plan.source_stop}\n"
            f"To: {plan.destination_stop}\n\n"
        )

        self.result_text.insert(
            tk.END,
            f"Total Travel Time: {plan.total_time:.2f} minutes\n"
        )
        self.result_text.insert(
            tk.END,
            f"Transfers: {plan.number_of_transfers}\n\n"
        )

        for i, leg in enumerate(plan.legs, start=1):
            self.result_text.insert(tk.END, f"Leg {i}:\n", "subheader")
            self.result_text.insert(
                tk.END,
                f"  Route: {leg.route_id}\n"
                f"  Vehicle: {leg.vehicle_id}\n"
                f"  From: {leg.start_stop}\n"
                f"  To: {leg.end_stop}\n"
                f"  Wait: {leg.wait_time:.2f} min\n"
                f"  Travel: {leg.travel_time:.2f} min\n\n"
            )

        self.result_text.tag_config("header", font=("Helvetica", 12, "bold"))
        self.result_text.tag_config("subheader", font=("Helvetica", 11, "bold"))

    # =================================================
    # HIGHLIGHTING
    # =================================================

    def _highlight_plan(self, plan):
        for leg in plan.legs:
            route = self.network.get_route(leg.route_id)

            start_index = route.get_stop_index(leg.start_stop)
            end_index = route.get_stop_index(leg.end_stop)

            if start_index is None or end_index is None:
                continue

            n = len(route.stops)

            if route.route_type == "linear":
                if start_index <= end_index:
                    indices = range(start_index, end_index)
                else:
                    indices = range(end_index, start_index)

                for i in indices:
                    if i < len(self.route_lines[route.route_id]):
                        self.canvas.itemconfig(
                            self.route_lines[route.route_id][i],
                            fill="orange",
                            width=4
                        )
            else:
                i = start_index
                steps = 0
                while i != end_index and steps < n:
                    if i < len(self.route_lines[route.route_id]):
                        self.canvas.itemconfig(
                            self.route_lines[route.route_id][i],
                            fill="orange",
                            width=4
                        )
                    i = (i + 1) % n
                    steps += 1

            self.canvas.itemconfig(self.stop_circles[leg.start_stop], fill="yellow")
            self.canvas.itemconfig(self.stop_circles[leg.end_stop], fill="yellow")

    def _reset_highlights(self):
        for route_id, lines in self.route_lines.items():
            for line_id in lines:
                self.canvas.itemconfig(line_id, fill="lightgray", width=2)

        for circle_id in self.stop_circles.values():
            self.canvas.itemconfig(circle_id, fill="#4da6ff")

    # =================================================
    # DRAW STATIC
    # =================================================

    def _get_stop_color(self, congestion):
        if congestion < 0.7:
            return "#ff4d4d"
        elif congestion < 0.85:
            return "#ff9933"
        else:
            return "#4da6ff"

    def _draw_stops(self):
        for stop in self.network.stops.values():
            x = stop.x
            y = stop.y

            r = 6
            color = self._get_stop_color(stop.congestion_factor)

            circle = self.canvas.create_oval(
                x - r, y - r,
                x + r, y + r,
                fill=color,
                outline="black"
            )

            self.stop_circles[stop.name] = circle

            self.canvas.create_text(
                x,
                y - 15,
                text=stop.name,
                font=("Helvetica", 9, "bold"),
                fill="black"
            )

    def _draw_routes(self):
        for route in self.network.routes.values():
            self.route_lines[route.route_id] = []

            for i in range(len(route.stops)):
                if route.route_type == "circular":
                    s1 = route.stops[i]
                    s2 = route.stops[(i + 1) % len(route.stops)]
                else:
                    if i >= len(route.stops) - 1:
                        break
                    s1 = route.stops[i]
                    s2 = route.stops[i + 1]

                line = self.canvas.create_line(
                    s1.x, s1.y,
                    s2.x, s2.y,
                    fill="lightgray",
                    width=2
                )

                self.route_lines[route.route_id].append(line)

    # =================================================
    # VEHICLES
    # =================================================

    def _draw_vehicles(self):
        for vehicle in self.network.get_all_vehicles():
            x, y = self._get_vehicle_position(vehicle)

            r = 7 if vehicle.vehicle_type == "bus" else 4
            color = "red" if vehicle.vehicle_type == "bus" else "green"

            vid = self.canvas.create_oval(
                x - r, y - r,
                x + r, y + r,
                fill=color,
                tags=("vehicle",)
            )

            self.vehicle_drawings[vehicle.vehicle_id] = vid

    def _get_vehicle_position(self, vehicle):
        route = vehicle.route
        index = vehicle.current_segment_index
        progress = vehicle.progress
        n = len(route.stops)

        start_stop = route.stops[index]

        if route.route_type == "circular":
            end_index = (index + 1) % n
        else:
            end_index = index + 1
            if end_index >= n:
                end_index = n - 1

        end_stop = route.stops[end_index]

        x = start_stop.x + (end_stop.x - start_stop.x) * progress
        y = start_stop.y + (end_stop.y - start_stop.y) * progress

        return x, y

    # =================================================
    # ANIMATION
    # =================================================

    def _update(self):
        if self.simulation_running:
            self.simulation.tick()

        current_time = self.simulation.get_current_time_str()
        self.time_label.config(text=f"Time: {current_time}")

        if self.simulation.get_peak_multiplier() < 1.0:
            self.peak_label.config(text="PEAK HOUR", fg="red")
        else:
            self.peak_label.config(text="OFF PEAK", fg="green")

        for vehicle in self.network.get_all_vehicles():
            x, y = self._get_vehicle_position(vehicle)
            vid = self.vehicle_drawings[vehicle.vehicle_id]

            r = 7 if vehicle.vehicle_type == "bus" else 4
            self.canvas.coords(
                vid,
                x - r, y - r,
                x + r, y + r
            )

        self.canvas.tag_raise("vehicle")

        self.root.after(100, self._update)

    # =================================================

    def _toggle_simulation(self):
        self.simulation_running = not self.simulation_running

    def run(self):
        self.root.mainloop()