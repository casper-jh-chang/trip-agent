"""Fetch Xiamen island street network + water + parks with OSMnx (same queries maptoposter uses), projected to UTM 50N."""
import pickle, sys, time
import osmnx as ox
OUT = sys.argv[1]
ox.settings.requests_timeout = 300
ox.settings.overpass_settings = "[out:json][timeout:{timeout}]{maxsize}"
ox.settings.use_cache = True
ox.settings.cache_folder = OUT + "/oxcache"
BBOX = (118.035, 24.418, 118.212, 24.566)  # left, bottom, right, top: Xiamen island + Gulangyu
t = time.time()
g = ox.graph_from_bbox(BBOX, network_type="all", truncate_by_edge=True, simplify=True, retain_all=True)
print("graph", len(g.nodes), len(g.edges), round(time.time() - t), "s", flush=True)
edges = ox.graph_to_gdfs(g, nodes=False)[["highway", "geometry"]].to_crs(32650)
water = ox.features_from_bbox(BBOX, tags={"natural": ["water", "bay", "strait"], "waterway": "riverbank"})
parks = ox.features_from_bbox(BBOX, tags={"leisure": "park", "landuse": "grass"})
keep = lambda df: df[df.geometry.type.isin(["Polygon", "MultiPolygon"])][["geometry"]].to_crs(32650)
pickle.dump({"edges": edges, "water": keep(water), "parks": keep(parks)}, open(OUT + "/xm_osm.pkl", "wb"))
print("done edges", len(edges), "water", len(water), "parks", len(parks), round(time.time() - t), "s")
