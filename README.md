# Kathmandu Transport Simulator

A Python desktop app for exploring a sample Kathmandu Valley bus network. Watch buses and microbuses move across a schematic map, then pick two stops to see a suggested trip and its estimated wait and ride times.

The default network defines **24 stops, 7 routes, and 31 simulated vehicles**. It runs locally with Tkinter and needs no API keys, database, or external map service.

![Tkinter map and route planner showing a trip from Pepsicola to Gwarko with one transfer at Koteshwor](docs/simulator.png)

*Example: a simulated trip from Pepsicola to Gwarko. The highlighted path and travel times are not live transit directions.*

## Quick start

You need **Python 3 with Tkinter** and a graphical desktop. No `pip install` is required. The app was checked with Python 3.13 and Tk 8.6 on Linux.

```bash
git clone https://github.com/sijan2006/ktm-transport-simulator.git
cd ktm-transport-simulator
python3 main.py
```

Run from the repository root so the app can find `config/`. Use your own Python installation, not the `venv/` checked into the repo.

To check Tk support, run `python3 -m tkinter` and look for a small test window. If Tkinter is missing on Debian or Ubuntu, install `python3-tk` for the system Python. On Windows, use `py -3` in place of `python3` if you use the Python launcher.

## Try the route planner

1. Choose a **Source** and **Destination** in the dropdowns.
2. Click **Find Route**. The map highlights the selected route in orange and the leg endpoints in yellow. The panel shows the route and vehicle for each leg, along with its estimated wait and travel time.
3. Use **Pause / Resume** to freeze or restart the simulation clock. Click **Find Route** again to calculate a new trip after vehicles have moved.

| Try this trip | What to look for |
| --- | --- |
| **Gwarko → Satdobato** | A direct trip on route `R3`. |
| **Pepsicola → Gwarko** | A one-transfer trip. The screenshot shows `R6` to Koteshwor, then `R3` to Gwarko. |

Vehicle speeds are randomized, so the selected vehicle and estimated times can change between runs. Enlarge the window if the map or results are clipped.

## How it works

- **The simulation** reads the stop and route data, then places vehicles along six linear routes and one circular route. It advances one simulated minute at a time. Vehicle movement accounts for stop-level congestion, time spent at stops, and slower speeds during simulated peak hours.
- **The route planner** estimates arrivals from current vehicle positions and considers up to two eligible vehicles per route for each leg. It compares direct trips with one-transfer trips, where the second vehicle must arrive at or after the first leg's estimated arrival. It picks the candidate with the lowest total wait and ride time.

### Where to read the code

| File | Responsibility |
| --- | --- |
| [`main.py`](main.py) | Loads the sample network, sets vehicle counts, and opens the app. |
| [`engine/transport_network.py`](engine/transport_network.py) | Loads JSON and places vehicles along the routes. |
| [`engine/simulation_engine.py`](engine/simulation_engine.py) and [`models/vehicle.py`](models/vehicle.py) | Advance the clock, apply peak-hour speed changes, and update vehicle positions. |
| [`engine/routing_engine.py`](engine/routing_engine.py) | Builds and compares direct and one-transfer itineraries. Start at `find_best_route()`. |
| [`gui/app.py`](gui/app.py) | Draws the network, updates the map, and displays route results. |

## Change the sample network

- In [`config/stops.json`](config/stops.json), edit stop names, map positions, and congestion factors. The `x` and `y` values are canvas coordinates, not GPS coordinates.
- In [`config/routes.json`](config/routes.json), set each route's stop order and `distance_to_next` in kilometres. Stop names must match `stops.json`. For a circular route, the last distance closes the loop back to the first stop. A linear route's final stop has no `distance_to_next`.
- If you change route IDs or vehicle counts, update the `spawn_vehicles_evenly()` calls in [`main.py`](main.py), then restart the app.

## Scope and limitations

This is a simulation, not an official route map or a live bus tracker. The planner searches up to one transfer and uses simplified arrival and ride estimates; it does not model every delay shown in the animation. Not every configured stop has service: Kirtipur is drawn on the map but has no route in the sample network.

Built by [Sijan Sapkota](https://github.com/sijan2006).
