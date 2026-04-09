import json
import math
import os
import xml.etree.ElementTree as ET

from graph import Graph


EARTH_RADIUS_M = 6371000.0


def load_graph_from_json(filename):
    with open(filename, "r") as f:
        data = json.load(f)

    graph = Graph()

    for node in data["nodes"]:
        node_metadata = dict(node.get("metadata", {}))
        if "abbr" in node:
            node_metadata["abbr"] = node["abbr"]
        if "type" in node:
            node_metadata["type"] = node["type"]

        graph.add_node(
            node["id"],
            node["x"],
            node["y"],
            node_metadata
        )

    for edge in data["edges"]:
        graph.add_edge(
            edge["from"],
            edge["to"],
            edge["cost"],
            edge.get("bidirectional", True),
            edge.get("metadata", {})
        )

    return graph


def load_places_from_json(filename):
    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    places = {}
    for node in data["nodes"]:
        places[node["id"]] = {
            "x": node["x"],
            "y": node["y"],
            "abbr": node.get("abbr", node["id"][:3].upper()),
            "type": node.get("type", "place")
        }

    return places


def parse_osm_bounds(osm_root):
    bounds = osm_root.find("bounds")
    if bounds is None:
        raise ValueError("OSM file is missing <bounds>.")

    minlat = float(bounds.attrib["minlat"])
    minlon = float(bounds.attrib["minlon"])
    maxlat = float(bounds.attrib["maxlat"])
    maxlon = float(bounds.attrib["maxlon"])

    center_lat = (minlat + maxlat) / 2.0
    center_lon = (minlon + maxlon) / 2.0

    return {
        "minlat": minlat,
        "minlon": minlon,
        "maxlat": maxlat,
        "maxlon": maxlon,
        "center_lat": center_lat,
        "center_lon": center_lon
    }


def latlon_to_xy_meters(lat, lon, center_lat, center_lon):
    lat_rad = math.radians(lat)
    lon_rad = math.radians(lon)
    center_lat_rad = math.radians(center_lat)
    center_lon_rad = math.radians(center_lon)

    x = (lon_rad - center_lon_rad) * math.cos(center_lat_rad) * EARTH_RADIUS_M
    y = (lat_rad - center_lat_rad) * EARTH_RADIUS_M
    return x, y


def distance_meters(lat1, lon1, lat2, lon2):
    x1, y1 = latlon_to_xy_meters(lat1, lon1, lat1, lon1)
    x2, y2 = latlon_to_xy_meters(lat2, lon2, lat1, lon1)
    return math.hypot(x2 - x1, y2 - y1)


def is_walkable_way(tags):
    highway = tags.get("highway", "").lower()

    if highway in {"footway", "path", "pedestrian", "steps", "corridor"}:
        return True

    if highway == "cycleway" and tags.get("foot", "").lower() in {"yes", "designated", "permissive"}:
        return True

    if tags.get("foot", "").lower() in {"yes", "designated", "permissive"}:
        return True

    if tags.get("area", "").lower() == "yes":
        return False

    return False


def edge_metadata_from_tags(tags):
    highway = tags.get("highway", "").lower()

    accessible = True
    if highway == "steps":
        accessible = False

    indoor = tags.get("indoor", "").lower() == "yes"

    way_type = highway if highway else "walkway"

    return {
        "closed": False,
        "type": way_type,
        "accessible": accessible,
        "indoor": indoor
    }


def load_graph_from_osm(osm_filename):
    if not os.path.exists(osm_filename):
        raise FileNotFoundError(f"Could not find OSM file: {osm_filename}")

    tree = ET.parse(osm_filename)
    root = tree.getroot()

    bounds = parse_osm_bounds(root)
    center_lat = bounds["center_lat"]
    center_lon = bounds["center_lon"]

    raw_nodes = {}
    for node in root.findall("node"):
        node_id = node.attrib["id"]
        lat = float(node.attrib["lat"])
        lon = float(node.attrib["lon"])
        x, y = latlon_to_xy_meters(lat, lon, center_lat, center_lon)

        node_tags = {tag.attrib["k"]: tag.attrib["v"] for tag in node.findall("tag")}

        raw_nodes[node_id] = {
            "lat": lat,
            "lon": lon,
            "x": x,
            "y": y,
            "tags": node_tags
        }

    graph = Graph()

    used_node_ids = set()
    walkable_ways = []

    for way in root.findall("way"):
        tags = {tag.attrib["k"]: tag.attrib["v"] for tag in way.findall("tag")}

        if not is_walkable_way(tags):
            continue

        refs = [nd.attrib["ref"] for nd in way.findall("nd") if nd.attrib["ref"] in raw_nodes]

        if len(refs) < 2:
            continue

        walkable_ways.append((refs, tags))
        used_node_ids.update(refs)

    for node_id in used_node_ids:
        node = raw_nodes[node_id]
        graph.add_node(
            node_id,
            node["x"],
            node["y"],
            {
                "lat": node["lat"],
                "lon": node["lon"],
                **node["tags"]
            }
        )

    for refs, tags in walkable_ways:
        metadata = edge_metadata_from_tags(tags)

        for i in range(len(refs) - 1):
            a = refs[i]
            b = refs[i + 1]

            node_a = raw_nodes[a]
            node_b = raw_nodes[b]

            cost = distance_meters(node_a["lat"], node_a["lon"], node_b["lat"], node_b["lon"])

            graph.add_edge(
                a,
                b,
                cost,
                bidirectional=True,
                metadata=dict(metadata)
            )

    return graph


def snap_places_to_graph(osm_graph, places):
    snapped = {}

    place_items = list(places.items())
    if not place_items:
        return snapped

    graph_nodes = list(osm_graph.nodes.items())

    for place_name, place in place_items:
        px = place["x"]
        py = place["y"]

        best_node_id = None
        best_distance = float("inf")

        for node_id, node_data in graph_nodes:
            dx = node_data["x"] - px
            dy = node_data["y"] - py
            dist = math.hypot(dx, dy)

            if dist < best_distance:
                best_distance = dist
                best_node_id = node_id

        if best_node_id is None:
            continue

        snapped_node = osm_graph.nodes[best_node_id]

        snapped[place_name] = {
            "node_id": best_node_id,
            "x": snapped_node["x"],
            "y": snapped_node["y"],
            "abbr": place.get("abbr", place_name[:3].upper()),
            "type": place.get("type", "place"),
            "snap_distance": best_distance
        }

    return snapped