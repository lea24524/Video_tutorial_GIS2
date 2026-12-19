import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Comparing
    """)
    return


@app.cell
def _():
    import osmnx as ox
    import networkx as nx 
    import geopandas as gpd 
    from shapely.geometry import Point

    return Point, gpd, nx, ox


@app.cell
def _(ox):
    coordinates = ox.geocode('Universität Graz, Graz, Austria')
    latitude = coordinates[0]
    longitude = coordinates[1]
    return coordinates, latitude, longitude


@app.cell
def _(coordinates, latitude):
    print(coordinates)
    print(latitude)
    return


@app.cell
def _(latitude, longitude, ox):
    graph = ox.graph_from_point((latitude, longitude), network_type = 'walk', dist = 1200)
    return (graph,)


@app.cell
def _(graph):
    (len(graph.nodes), len(graph.edges), graph.graph["crs"])
    return


@app.cell
def _(graph, ox):
    graph_projected = ox.project_graph(graph,to_crs = "EPSG:32633")
    return (graph_projected,)


@app.cell
def _(graph_projected, ox):
    gdf_graph_full = ox.graph_to_gdfs(graph_projected, nodes=False, edges=True)
    return (gdf_graph_full,)


@app.cell
def _(graph_projected):
    graph_projected.graph["crs"]
    return


@app.cell
def _(graph_projected, ox, pt_uni_projected):
    start_node = ox.distance.nearest_nodes(graph_projected, pt_uni_projected.x[0], pt_uni_projected.y[0])
    return (start_node,)


@app.cell
def _(start_node):
    print(start_node)
    return


@app.cell
def _(graph_projected, start_node):
    print(graph_projected.nodes[start_node])
    return


@app.cell
def _(graph_projected, start_node):
    x = graph_projected.nodes[start_node]['x']
    y = graph_projected.nodes[start_node]['y']
    return x, y


@app.cell
def _(x, y):
    print(x, y)
    return


@app.cell
def _(Point, gpd, x, y):
    # this is the start_node in projected coordinates

    pt_node_projected = gpd.GeoSeries([Point(x, y)], crs="EPSG:32633")

    return (pt_node_projected,)


@app.cell
def _(Point, gpd, graph_projected, latitude, longitude):
    pt_uni_wgs = gpd.GeoSeries([Point(longitude, latitude)], crs="EPSG:4326")
    pt_uni_projected = pt_uni_wgs.to_crs(graph_projected.graph["crs"])
    return (pt_uni_projected,)


@app.cell
def _(pt_uni_projected):
    print(pt_uni_projected)
    return


@app.cell
def _(graph_projected, nx, start_node):
    reach = nx.ego_graph(graph_projected, start_node, radius = 800, distance = "length")
    return (reach,)


@app.cell
def _(reach):
    print(reach)
    return


@app.cell
def _(Point, x, y):
    circle = Point(x, y).buffer(800)
    print(circle.area)
    return (circle,)


@app.cell
def _(ox, reach):
    gdf_graph_reach = ox.graph_to_gdfs(reach, nodes=False, edges=True)
    return (gdf_graph_reach,)


@app.cell
def _(gdf_graph_reach):
    print(gdf_graph_reach.head())
    return


@app.cell
def _(gdf_graph_reach):
    print(gdf_graph_reach.crs)
    print(gdf_graph_reach.length)
    return


@app.cell
def _(gdf_graph_reach):
    shape = gdf_graph_reach.geometry.union_all().convex_hull
    print(shape.area)
    return (shape,)


@app.cell
def _(gdf_graph_full, gdf_graph_reach):
    len(gdf_graph_reach)
    len(gdf_graph_full)
    return


@app.cell
def _(circle, gdf_graph_full, gdf_graph_reach, gpd, pt_node_projected, shape):
    ax3 = gdf_graph_full.plot(color="lightgrey", linewidth=0.5)
    gdf_graph_reach.plot(ax=ax3, color="red", zorder = 2)
    gpd.GeoSeries([circle], crs="EPSG:32633").plot(ax=ax3, facecolor="none", edgecolor="blue", zorder =3)
    pt_node_projected.plot(ax=ax3, color="black", markersize=40, zorder = 4)
    gpd.GeoSeries([shape], crs="EPSG:32633").plot(ax=ax3, facecolor="none", edgecolor="green", zorder = 5)
    return


@app.cell
def _(pt_node_projected):
    print(pt_node_projected.crs)
    return


@app.cell
def _(circle, reach, shape):
    print(len(reach.nodes))
    print(shape.area)
    print(circle.area)
    print(shape.area / circle.area * 100)
    return


if __name__ == "__main__":
    app.run()
