from prometheus_client import Counter, Histogram, Gauge

requests_total = Counter('fleet_requests_total', 'Total requests', ['endpoint'])
latency = Histogram('fleet_request_latency_seconds', 'Latency', ['endpoint'])
alerts_created = Counter('alerts_created_total', 'Alerts created', ['type'])
fuel_liters_total = Counter('fuel_liters_total', 'Liters fueled', ['vehicle_id'])
fuel_cost_total = Counter('fuel_cost_total', 'Fuel cost total', ['vehicle_id'])
distance_km_total = Counter('distance_km_total', 'Distance driven km', ['vehicle_id'])
