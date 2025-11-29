import os, requests
OSRM_URL = os.getenv('OSRM_URL','http://osrm:5000')

def route_eta(origin: tuple, dest: tuple):
    s = f"{origin[1]},{origin[0]};{dest[1]},{dest[0]}"
    url = f"{OSRM_URL}/route/v1/driving/{s}?overview=false&alternatives=false&steps=false"
    r = requests.get(url, timeout=5)
    r.raise_for_status()
    data = r.json()
    if not data.get('routes'): return None
    route = data['routes'][0]
    return { 'distance_km': route['distance']/1000.0, 'duration_min': route['duration']/60.0 }

def match_path(points: list):
    coords = ';'.join([f"{p['lon']},{p['lat']}" for p in points])
    params = 'geometries=geojson&overview=full&steps=false'
    if all('ts' in p for p in points):
        ts = ';'.join([str(int(p['ts'])) for p in points])
        params += f"&timestamps={ts}"
    url = f"{OSRM_URL}/match/v1/driving/{coords}?{params}"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    data = r.json()
    if not data.get('matchings'):
        return None
    m = data['matchings'][0]
    return { 'geometry': m['geometry'], 'confidence': m.get('confidence', None) }
