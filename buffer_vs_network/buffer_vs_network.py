import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Comparing a circular buffer with the street network
    ## How far can I go on a 800m walk from Uni Graz compared to 800m linear distance?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Using networkx function ego_graph
    """)
    return


@app.cell
def _():
    # importing all the necessary libraries

    import osmnx as ox
    import networkx as nx 
    import geopandas as gpd 
    from shapely.geometry import Point
    import sklearn

    return Point, gpd, nx, ox


@app.cell
def _(ox):
    # First, getting the coordinates of the University of Graz using the geocode function from osmnx

    coordinates = ox.geocode('Universität Graz, Graz, Austria')
    latitude = coordinates[0]
    longitude = coordinates[1]
    return latitude, longitude


@app.cell
def _(latitude, longitude):
    # The coordinates are expressed in degrees (longitude and latitude), using the WGS84 coordinate reference system (EPSG:4326)
    # This is the coordinate system expected by many OSMnx functions.

    print(latitude)
    print(longitude)
    return


@app.cell
def _(latitude, longitude, ox):
    # We are downloading the street network, around the point of the university's coordinates
    # search distance from the starting point of 1200m 

    graph = ox.graph_from_point((latitude, longitude), network_type = 'walk', dist = 1200)
    return (graph,)


@app.cell
def _(graph, ox):
    # projecting the graph to a different crs (UTM Zone 33N), so we can work with distances in meters.
    # also saving the projected graph as a geodata frame 


    graph_projected = ox.project_graph(graph,to_crs = "EPSG:32633")
    gdf_full = ox.graph_to_gdfs(graph_projected, nodes=False, edges=True)
    return gdf_full, graph_projected


@app.cell
def _(Point, gpd, graph_projected, latitude, longitude, ox):
    # to calculate walking routes from the university, we need a node as a starting point.
    # so we are looking for the nearest node to our university with ox.distance

    # first we need to save the coordinates as a point with a coordinate reference system
    # and then transform that point to the same crs as the graph_projected


    pt_uni_wgs = gpd.GeoSeries([Point(longitude, latitude)], crs="EPSG:4326")
    pt_uni_projected = pt_uni_wgs.to_crs(graph_projected.graph["crs"])

    start_node = ox.distance.nearest_nodes(graph_projected, pt_uni_projected.x[0], pt_uni_projected.y[0])
    return (start_node,)


@app.cell
def _(graph_projected, start_node):
    # now we are getting the coordinates from the nearest network node, which we will use as a starting point 

    x = graph_projected.nodes[start_node]['x']
    y = graph_projected.nodes[start_node]['y']
    return x, y


@app.cell
def _(Point, gpd, x, y):
    # we are turning the coordinates into a GeoSeries, so GeoPandas can treat them as a geometric point with a crs

    pt_node = gpd.GeoSeries([Point(x, y)], crs="EPSG:32633")
    return (pt_node,)


@app.cell
def _(graph_projected, nx, ox, start_node):
    # using the ego_graph function, we are finding all the parts of the network that can be reached within 800m walking distance of the starting node. 
    # the result is a smaller network
    # ego_graph keeps only nodes within the 800m and the edges between nodes

    reach = nx.ego_graph(graph_projected, start_node, radius = 800, distance = "length")
    gdf_reach = ox.graph_to_gdfs(reach, nodes = False, edges = True)
    return (gdf_reach,)


@app.cell
def _(Point, x, y):
    # now we are creating a circle with a 800m radius and calculating its area 

    circle = Point(x, y).buffer(800)
    circle_area = circle.area
    return circle, circle_area


@app.cell
def _(gdf_reach):
    # creating a polygon around the reachable walking network and calculating its area 

    shape = gdf_reach.geometry.union_all().convex_hull
    shape_area = shape.area
    return shape, shape_area


@app.cell
def _(circle, gdf_full, gdf_reach, gpd, pt_node, shape):
    # plotting the whole network, the 800m buffer, the reachable network with the polygon around it and the starting node 

    ax3 = gdf_full.plot(color="lightgrey", linewidth=0.5)
    gdf_reach.plot(ax=ax3, color="red", zorder = 2)
    gpd.GeoSeries([circle], crs="EPSG:32633").plot(ax=ax3, facecolor="none", edgecolor="blue", zorder =3)
    pt_node.plot(ax=ax3, color="black", markersize=40, zorder = 4)
    gpd.GeoSeries([shape], crs="EPSG:32633").plot(ax=ax3, facecolor="none", edgecolor="green", zorder = 5)
    return


@app.cell
def _(circle_area, shape_area):
    print (f"Percentage of this 800m buffer zone that is reachable on a 800m walk: {shape_area/circle_area *100:.2f} %")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Summary

    ego_graph can be used to calculate service areas: regions you can reach from a location within a set distance or travel time

    Importance of crs! This only works with a projected crs, when you work with distances in meters

    Convex hull (shape_area) is only an approximation of the reachable area (includes spaces between streets)

    Results also depend on quality and completeness of the OSM walking network
    """)
    return


if __name__ == "__main__":
    app.run()
