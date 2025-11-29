from typing import List

def point_in_polygon(lat: float, lon: float, polygon_coords: List[List[float]]) -> bool:
    x, y = lon, lat
    inside = False
    n = len(polygon_coords)
    for i in range(n):
        x1, y1 = polygon_coords[i-1][1], polygon_coords[i-1][0]
        x2, y2 = polygon_coords[i][1], polygon_coords[i][0]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1):
            inside = not inside
    return inside
