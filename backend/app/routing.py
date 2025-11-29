from fastapi import APIRouter, Body
from ortools.constraint_solver import pywrapcp, routing_enums_pb2
import math
from .osrm_client import route_eta, match_path

router_rt = APIRouter()

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2-lat1)
    dlambda = math.radians(lon2-lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2*R*math.asin(math.sqrt(a))

@router_rt.post('/routing/vrp')
async def vrp(data: dict):
    dep = data['dep']
    stops = data['stops']
    vehicles = data.get('vehicles', 1)
    capacity = data.get('capacity', 100)
    points = [dep] + [s[:2] for s in stops]
    N = len(points)
    dist = [[0]*N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            if i==j: continue
            dist[i][j] = int(haversine(points[i][0], points[i][1], points[j][0], points[j][1])*1000)
    manager = pywrapcp.RoutingIndexManager(N, vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)
    def distance_callback(i, j):
        return dist[manager.IndexToNode(i)][manager.IndexToNode(j)]
    transit_cb = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_cb)
    demands = [0] + [int(s[2]) for s in stops]
    def demand_callback(i):
        return demands[manager.IndexToNode(i)]
    demand_cb = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(demand_cb, 0, [capacity]*vehicles, True, 'Capacity')
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    solution = routing.SolveWithParameters(search_parameters)
    routes = []
    if solution:
        for v in range(vehicles):
            idx = routing.Start(v)
            route = []
            while not routing.IsEnd(idx):
                node = manager.IndexToNode(idx)
                route.append(node)
                idx = solution.Value(routing.NextVar(idx))
            routes.append(route)
    return {"routes": routes}

@router_rt.post('/routing/eta')
async def eta(payload: dict = Body(...)):
    res = route_eta(tuple(payload['origin']), tuple(payload['dest']))
    return res or {"error":"no-route"}

@router_rt.post('/routing/match')
async def match(payload: dict = Body(...)):
    res = match_path(payload['points'])
    return res or {"error":"no-match"}
