from engine.transport_network import TransportNetwork
from engine.simulation_engine import SimulationEngine
from engine.routing_engine import RoutingEngine
from gui.app import TransportApp


def main():
    network = TransportNetwork()
    network.load_stops("config/stops.json")
    network.load_routes("config/routes.json")

    # Spawn vehicles
    network.spawn_vehicles_evenly("R1", 6)
    network.spawn_vehicles_evenly("R2", 3)
    network.spawn_vehicles_evenly("R3", 8)
    network.spawn_vehicles_evenly("R4", 3)
    network.spawn_vehicles_evenly("R5", 4)
    network.spawn_vehicles_evenly("R6", 4)
    network.spawn_vehicles_evenly("R7", 3)

    sim = SimulationEngine(network)

    app = TransportApp(network, sim)
    app.run()
    print("Total stops:", len(network.stops))


if __name__ == "__main__":
    main()