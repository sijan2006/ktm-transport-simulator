class Stop:
    def __init__(self, name: str, x: float, y: float, congestion_factor: float = 1.0):
        self.name = name
        self.x = x
        self.y = y
        self.congestion_factor = congestion_factor
        self.routes = []

    def add_route(self, route):
        if route not in self.routes:
            self.routes.append(route)

    def __repr__(self):
        return f"Stop({self.name})"