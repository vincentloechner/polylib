"""
lbl_plot.py — Visualizing LBLs with pyvista.
Typical usage:
    from pypolylib import LBL
    a = LBL("{(i, j) | 1 <= i <= 10, 1 <= j <= 10}")
    a.plot()
"""
from . import _core as pl
from . import lbl

import math
import warnings

# Do not depend on the optional python modules, only warn the user that
# plotting is not available if they are not installed.
# Raise an error if trying to call a function that requires the module.
class _MissingModule:
    module_name: str
    def __init__(self, module_name):
        self.module_name = module_name
        warnings.warn(f"Missing python module {module_name}. ")
    def __getattr__(self, name):
        raise ImportError(
            f"{self.module_name} is required for this functionality. "
            f"Install it with 'pip install {self.module_name}'."
        )

try:
    import numpy as np
except ImportError:
    np = _MissingModule("numpy")
try:
    from scipy import spatial
except ImportError:
    spatial = _MissingModule("scipy")

# plotting libs:
# this one is standard:
import colorsys

try:
    import pyvista as pv
    try:
        from pyvistaqt import BackgroundPlotter as _BasePlotter
        HAS_PYVISTAQT = True
    except (ImportError, RuntimeError):
        _BasePlotter = pv.Plotter
        # Background running plotter and opacity control will not be available.
        # Do not warn the user, it's annoying if printed out each time you
        # import the module:
        # pyvistaqt = _MissingModule(
        #    "pyvistaqt/PyQt6 (background plotting and opacity unsupported)")
        # This boolean will be tested and there will be a warning printed out
        # if trying to plot in background or set opacity:
        HAS_PYVISTAQT = False
except ImportError:
    pv = _MissingModule("pyvista")
    _BasePlotter = None
    HAS_PYVISTAQT = False



# this constant is used to artificially bound an unbounded lbl being plotted,
# it is the ray/line multiplier to extend the bounding box from the vertices.
RAY_MULT = 6


# this class is used to store a single LBL to be plotted.
# Contains everything that's needed to plot the right convex object
# (3D lattice, vertices/rays/lines, etc.). Can be unbounded!
# Keep a reference to the origin union of LBLs here to avoid garbage collection
# (necessary for background plotting)
class _LBL_view:
    def __init__(self, lbl, color, lat, p, show_points):
        self.lbl = lbl
        self.color = color
        self.show_points = show_points
        self.lat = lat
        self.poly_coordinate = p
        self.poly_convex_hull = p.image(lat)    # always 3D in (x,y,z)
                                                # (but geometry can be smaller)
        # keep a list of vertices, rays, lines in the view for later use
        self.vrl = _get_vertices(self.poly_convex_hull)
        if self.vrl[1].size > 0 or self.vrl[2].size > 0:
            self.is_bounded = False
        else:
            self.is_bounded = True


if _BasePlotter is not None:
    # pyvista has been successfully imported

    # global: allow pyvista to plot polyhedra that have no integer points
    pv.global_theme.allow_empty_mesh = True

    # this is my plotter class, to plot LBLs and set object colors.
    # It inherits from _BasePlotter: pyvistaqt Background Plotter if available,
    # otherwise it inherits from pyvista Plotter
    class MyWindow(_BasePlotter):   # type: ignore[reportGeneralTypeIssues]
        def __init__(self, *args,  **kwargs):
            self.hue = 0.0
            self._3D:bool = False   # stays False if all LBLs are 2D or less.
            self.all_bounded = True # False if any of the LBLs is unbounded
            self.LBL_views = []     # List of single LBL view's
            self.my_origin = []     # origin of the (first) plot, reused in all
                                    # plots for windows view consistency
            super().__init__(**kwargs)

        # round robbin hue, this is a pretty nice generator of various colors
        def color(self):
            self.hue = (self.hue + 0.618033988749895) % 1.0
            return colorsys.hsv_to_rgb(self.hue, .65, .9)


# A new window will be opened and stored at the end of this global list at
# each call to the plot function (unless subplot == True)
_lbl_plot_window: list["MyWindow | None"] = [None]


# main plotting function
def lbl_plot(
        lbl, *args,
        show_points=True, subplot=False, show_grid="custom", color=None,
        bg=False, opacity=1, **kwargs
    ):
    """
    Plots the LBL using the pyvista plotting library

    Optional arguments:
    - show_points (boolean): draw points that are part of the LBL
      (default: True)
    - subplot (boolean): set this to True if you want to plot another LBL
        in the same window -it will be rendered later in that case
        (default: False)
    - show_grid (string): 'custom', 'full box', 'pyvista' or None
        can be extended in future versions (default: 'custom')
    - color (string): color used to plot this object (default: random for each
        single LBL of the union)
    - bg (boolean): background task, non blocking (default: False)
    - opacity (float): this window opacity (default: 1.0)
    - title (string): window title (needs to be set by the first call if there
        are subplots)
    """
    global _lbl_plot_window

    if isinstance(pv, _MissingModule):
        pv.fail()

    # get the last opened window or open a new one
    if _lbl_plot_window[-1] is None:
        plotter = MyWindow(**kwargs)
        _lbl_plot_window[-1] = plotter
    else:
        plotter = _lbl_plot_window[-1]

    # build a python list of single LBL views and add it to plotter.LBL_views:
    node = lbl._lbl
    while node is not None:
        if node.Lat.nbrows - 1 >= 3:
            plotter._3D = True
        lat = _lat3D(node.Lat)  # always project to a 3D space
                                # (can increase or decrease the dimension)!
        # loop over polyhedra inside node
        p = node.P
        while p is not None:
            # add each single LBL view to the list
            view = _LBL_view(lbl, color, lat, p, show_points)
            if not view.is_bounded:
                plotter.all_bounded = False
            plotter.LBL_views.append(view)

            p = p.next
        node = node.next
    # done building the view


    # if subplot is True do not render anything yet: the next call will add
    # some LBLs in the same window (to the view list) and do the rendering
    if not subplot:
        # this is the main part that will render all single LBLs
        _render_LBLs(plotter)
        if not plotter._3D:
            # this is a 2D plot in a 3D scene, disable z-axis:
            plotter.enable_2d_style()
            plotter.view_xy()

        if show_grid == "custom":
            _show_grid(plotter)
        elif show_grid == "full box":
            _show_grid(plotter, full_bbox=True)
        elif show_grid == "pyvista":
            plotter.show_grid()
        else:
            warnings.warn(f"unknown option: show_grid = '{show_grid}'")

        plotter.reset_camera()
        plotter.enable_parallel_projection()

        # set the same scale in all opened windows (if there are more than one)
        if len(_lbl_plot_window) > 1:
            _set_global_scale()

        if opacity < 1.0:
            if HAS_PYVISTAQT:
                plotter.app_window.setWindowOpacity(opacity)
            else:
                warnings.warn("No working pyvistaqt/PyQt found, cannot set plotter window opacity.")


        if bg and not HAS_PYVISTAQT:
            warnings.warn("No working pyvistaqt/PyQt found, cannot open plotter windows in background.")

        # update window (get in blocking graphical loop if not HAS_PYVISTAQT)
        plotter.show()

        if bg and HAS_PYVISTAQT:
            # will open a new window in a subsequent call
            _lbl_plot_window.append(None)
        else:
            if HAS_PYVISTAQT:
                # blocking graphical loop here:
                plotter.app.exec()

            # make sure to close all remaining windows when this ends
            for w in _lbl_plot_window:
                if w:
                    w.close()
                del w
            _lbl_plot_window = [None]



def _render_LBLs(plotter):
    """
    Render all single LBLs in the plotter.LBL_views list.
    """
    # if some LBLs are unbounded, compute a bounding box globally for the
    # window and add it to all unbounded LBLs.
    bbox = None
    bbox_large = None
    if not plotter.all_bounded:
        # get the matrix of constraints of the bounding box
        bbox = _bounding_box_lbl(plotter.LBL_views)
        constant_dim = bbox.nbcolumns - 1
        bbox_large = bbox.copy()
        for i in range(0, bbox_large.nbrows, 2):
            bbox_large[i, constant_dim] += 100
            bbox_large[i+1, constant_dim] += 100

    # loop over LBL views to plot them
    for view in plotter.LBL_views:
        if view.color is None:
            view.color = plotter.color() # get a random color
        lat = view.lat
        poly_coordinate = view.poly_coordinate
        poly_convex_hull = view.poly_convex_hull
        poly_large_hull = None

        if not view.is_bounded:
            # compute poly_bounded: bound it to the bbox
            poly_large_hull = poly_convex_hull.add_constraints(bbox_large)
            poly_convex_hull = poly_convex_hull.add_constraints(bbox)
            bounded_coord = poly_convex_hull.preimage(lat)
            poly_coordinate = poly_coordinate.intersect(bounded_coord)

        mesh, unbounded_mesh = _poly2pyvista(poly_convex_hull, view, poly_large_hull)

        if mesh is not None:
            plotter.add_mesh(mesh,
                             show_edges=True,
                             opacity=.35, color=view.color)
            if unbounded_mesh is not None:
                # better transparency rendering (or not)
                # plotter.enable_depth_peeling()
                plotter.add_mesh(unbounded_mesh,
                                 show_edges=True,
                                 opacity=.3, color=view.color)

        if view.show_points:
            points = list(lbl._iter_single_lbl(lat, poly_coordinate,
                                                    set()))
            plotter.add_mesh(
                pv.PolyData(np.asarray(points, dtype=float)),
                opacity=.5, color=view.color,
                point_size=16, render_points_as_spheres=True
            )


def _set_global_scale():
    max_scale = max(p.camera.parallel_scale for p in _lbl_plot_window \
                                            if p is not None)
    # set all scales first
    for p in _lbl_plot_window:
        if p is not None:
            p.camera.parallel_scale = max_scale
    # and only then do the updates
    for p in _lbl_plot_window:
        if p is not None:
            p.update()


def _darker(color, factor=0.7):
    """
    Convert a color to darker (or lighter) version.
    """
    c = pv.Color(color)
    h, l, s = colorsys.rgb_to_hls(*c.float_rgb)
    l *= factor
    return colorsys.hls_to_rgb(h, l, s)


def _show_grid(plotter, color="red", full_bbox=False):
    """
    Draw the coordinates of the origin, axes along i, j(, k), and
    grids in the basis planes.
    """
    def _line(p1, p2):
        plotter.add_mesh(pv.Line(p1, p2), line_width=1,
                        show_scalar_bar=False, color=color)

    _3D = plotter._3D
    text_color = _darker(color, .4)

    # set bounds
    xmin, xmax, ymin, ymax, zmin, zmax = plotter.bounds
    xmin = np.floor(xmin); ymin = np.floor(ymin); zmin = np.floor(zmin)
    xmax = np.ceil(xmax); ymax = np.ceil(ymax); zmax = np.ceil(zmax)

    if len(_lbl_plot_window) <= 1:
        origin = np.array([xmin, ymin, zmin])
        if xmin < 0 and xmax > 0: origin[0] = 0.
        if ymin < 0 and ymax > 0: origin[1] = 0.
        if zmin < 0 and zmax > 0: origin[2] = 0.
        # save the origin of this plot, will be reused
        # by all plots if there are multiple ones
        plotter.my_origin = origin
    else:
        origin = _lbl_plot_window[0].my_origin
        xmin = min(xmin, origin[0])
        xmax = max(xmax, origin[0])
        ymin = min(ymin, origin[1])
        ymax = max(ymax, origin[1])
        zmin = min(zmin, origin[2])
        zmax = max(zmax, origin[2])

    # draw axes:
    plotter.add_mesh(
        pv.Line((xmin, origin[1], origin[2]), (xmax, origin[1], origin[2])),
        line_width=3, show_scalar_bar=False, color=color,)
    plotter.add_mesh(
        pv.Line((origin[0], ymin, origin[2]), (origin[0], ymax, origin[2])),
        line_width=3, show_scalar_bar=False, color=color,)
    if _3D:
        plotter.add_mesh(
            pv.Line((origin[0], origin[1], zmin), (origin[0], origin[1], zmax)),
            line_width=3, show_scalar_bar=False, color=color,)

        # and origin coordinates
        plotter.add_point_labels([origin],
            [f"({origin[0]:g}, {origin[1]:g}, {origin[2]:g}) "],
            always_visible=True,
            text_color=text_color, shape_opacity=0.0,
            justification_horizontal = "right", justification_vertical = "top",
        )
    else:
        # 2D, only (i, j):
        plotter.add_point_labels([origin],
            [f"({origin[0]:g}, {origin[1]:g}) "],
            always_visible=True,
            text_color=text_color, shape_opacity=0.0,
            justification_horizontal = "right", justification_vertical = "top",
        )

    # i/j/k directions
    if xmax != origin[0]:
        plotter.add_point_labels(
            [(xmax, origin[1], origin[2])],
            [f"i={int(xmax)}"],
            always_visible=True,
            text_color=text_color, shape_opacity=0.0,
            justification_horizontal = "right", justification_vertical = "top",
        )
    if ymax != origin[1]:
        plotter.add_point_labels(
            [(origin[0], ymax, origin[2])],
            [f"j={int(ymax)}"],
            always_visible=True,
            text_color=text_color, shape_opacity=0.0,
            justification_horizontal = "right", justification_vertical = "top",
        )
    if _3D:
        if zmax != origin[2]:
            plotter.add_point_labels(
                [(origin[0], origin[1], zmax)],
                [f"k={int(zmax)}"],
                always_visible=True,
                text_color=text_color, shape_opacity=0.0,
                justification_horizontal = "right",
                justification_vertical = "top",
            )

    # scale *10 if too many points
    LARGE = 50
    xscale = yscale = zscale = 1
    while (xmax-xmin)/xscale > LARGE: xscale *= 10
    while (ymax-ymin)/yscale > LARGE: yscale *= 10
    if _3D:
        while (zmax-zmin)/zscale > LARGE: zscale *= 10

    if not full_bbox:
        # grid at origin in x/y/z planes:
        for x in range(int(xmin), int(xmax) + 1, xscale):
            # in plane z = origin[2]
            _line((x, ymin, origin[2]), (x, ymax, origin[2]))
            if _3D:
                # in plane y = origin[1]
                _line((x, origin[1], zmin), (x, origin[1], zmax))

        for y in range(int(ymin), int(ymax) + 1, yscale):
            # in plane z = origin[2]
            _line((xmin, y, origin[2]), (xmax, y, origin[2]))
            if _3D:
                # in plane x = origin[0]
                _line((origin[0], y, zmin),(origin[0], y, zmax))

        if _3D:
            for z in range(int(zmin), int(zmax) + 1, zscale):
                # in plane x = origin[0]
                _line((origin[0], ymin, z), (origin[0], ymax, z))
                # in plane y = origin[1]
                _line((xmin, origin[1], z), (xmax, origin[1], z))

    else: # if full_bbox:
        # grid at min/max in x/y/z planes:
        for x in range(int(xmin), int(xmax) + 1, xscale):
            # in plane z = origin[2]->zmin and zmax
            _line((x, ymin, zmin), (x, ymax, zmin))
            _line((x, ymin, zmax), (x, ymax, zmax))
            if _3D:
                # in plane y = origin[1]->ymin and ymax
                _line((x, ymin, zmin), (x, ymin, zmax))
                _line((x, ymax, zmin), (x, ymax, zmax))

        for y in range(int(ymin), int(ymax) + 1, yscale):
            # in plane z = origin[2]->zmin and zmax
            _line((xmin, y, zmin), (xmax, y, zmin))
            _line((xmin, y, zmax), (xmax, y, zmax))
            if _3D:
                # in plane x = origin[0]->xmin and xmax
                _line((xmin, y, zmin),(xmin, y, zmax))
                _line((xmax, y, zmin),(xmax, y, zmax))

        if _3D:
            for z in range(int(zmin), int(zmax) + 1, zscale):
                # in plane x = origin[0]->
                _line((xmin, ymin, z), (xmin, ymax, z))
                _line((xmax, ymin, z), (xmax, ymax, z))
                # in plane y = origin[1]->
                _line((xmin, ymin, z), (xmax, ymin, z))
                _line((xmin, ymax, z), (xmax, ymax, z))


def _bounding_box_lbl(lbl_views):
    """Compute a bounding box of a list of lbl_views.

    Get *all* vertices, rays, and lines of all polyhedra, then compute a box of
    vertices + RAY_MULT*rays +- RAY_MULT*lines.

    Return a PolyLib matrix of constraints of the bounding box.
    """
    if not lbl_views:
        # empty lbl?
        return None
    # all poly's (convex hulls) have the same dimension
    dim = lbl_views[0].poly_convex_hull.dimension

    # all vertices/rays/lines of all hulls
    vertices = []
    rays = []
    lines = []
    for view in lbl_views:
        vertices.extend(view.vrl[0])
        rays.extend(view.vrl[1])
        lines.extend(view.vrl[2])

    # vertices is a non-empty list of tuples of floats
    # rays+lines is a non-empty list of tuples of integers
    vmini = [0] * dim
    vmaxi = [0] * dim
    for d in range(dim):
        vmini[d] = min(vertices[v][d] for v in range(len(vertices)))
        vmaxi[d] = max(vertices[v][d] for v in range(len(vertices)))
    # we now have a min and max value of vertices coordinates
    # keep min/max values in the view for later use

    # for view in lbl_views:
    #     view._bbox_hard = np.array([mini, maxi], dtype=float)
    mini = list(vmini)
    maxi = list(vmaxi)
    # scan the rays to add them to the mini/maxi values
    for r in rays:
        for d in range(dim):
            mini[d] = min(mini[d], vmini[d] + RAY_MULT * r[d])
            maxi[d] = max(maxi[d], vmaxi[d] + RAY_MULT * r[d])
    # scan the lines to add/substract them to the mini/maxi values if needed
    for l in lines:
        for d in range(dim):
            mini[d] = min(mini[d], vmini[d] + RAY_MULT * l[d])
            mini[d] = min(mini[d], vmini[d] - RAY_MULT * l[d])
            maxi[d] = max(maxi[d], vmaxi[d] + RAY_MULT * l[d])
            maxi[d] = max(maxi[d], vmaxi[d] - RAY_MULT * l[d])

    # # keep min/max values in the view for later use
    # for view in lbl_views:
    #     view._bbox = np.array([mini, maxi], dtype=float)

    # compute the constraints to be added to the hull polyhedra:
    constraints_str = f"{dim * 2} {dim + 2}\n"
    for i in range(dim):
        cons = ["1"] + ["0"] * (dim + 1)
        cons[dim + 1] = str(math.floor(-mini[i]))
        cons[i + 1] = "1"    # x >= mini[d]
        constraints_str += " ".join(cons) + "\n"
        cons[dim + 1] = str(math.ceil(maxi[i]))
        cons[i + 1] = "-1"    # x <= maxi[d]
        constraints_str += " ".join(cons) + "\n"
    bbox_constraints = pl.matrix_read_from_string(constraints_str)

    return bbox_constraints


# TODO: everything could be computed in this function, the bounded convex hull,
# the unbounded convex hull, the clip box(es), and the integer points.
# Everything could be added in a list of meshes to be plotted.
# or even plotted directly in this function, controlling opacity
def _poly2pyvista(poly, view, poly_large_hull, pad_ratio=0.2):
    """Transform a PolyLib 3D Polyhedron into a PyVista polyhedron.

    poly is the bounded polyhedron (with bounding box constraints added)
    view is the _LBL_view object containing the original unbounded polyhedron
        and its vertices/rays/lines
    """
    vrl = view.vrl
    vertices, _, _ = _get_vertices(poly)    # this one is bounded

    # 1. Build the finite bounded core
    core_faces = build_poly_faces(vertices, poly, view.poly_convex_hull)
    bounded_mesh = pv.PolyData(vertices, core_faces)

    # unbounded:
    if vrl[1].size > 0 or vrl[2].size > 0:
        # 2. Compute a larger clip box around the finite vertices
        mins, maxs = vertices.min(axis=0), vertices.max(axis=0)
        span = max((maxs - mins).max(), 1.0)
        pad = span * pad_ratio
        clip_bounds = (
            mins[0] - pad, maxs[0] + pad,
            mins[1] - pad, maxs[1] + pad,
            mins[2] - pad, maxs[2] + pad,
        )
        # useless:
        # bounded_mesh = bounded_mesh.clip_box(clip_bounds, invert=False)


        # 3. Build the extended polyhedron

        # # this does not work in 2D or less:
        # Push vertices far beyond the clip box along every ray direction
        # rays = np.vstack([vrl[1], vrl[2], -vrl[2]])
        # L = 6.0 * span
        # norms = np.linalg.norm(rays, axis=1, keepdims=True)
        # unit_rays = rays[norms.ravel() > 0] / norms[norms.ravel() > 0]
        # extended_pts = np.vstack([
        #     vertices,
        #     *(vertices + L * r for r in unit_rays),
        # ])
        # ext_hull = spatial.ConvexHull(extended_pts)
        # ext_faces = np.hstack(
        #     [np.full((len(ext_hull.simplices), 1), 3), ext_hull.simplices]
        # ).ravel()

        ext_vert, _, _ = _get_vertices(poly_large_hull)

        ext_faces = build_poly_faces(ext_vert, poly_large_hull, view.poly_convex_hull)
        ext_mesh = pv.PolyData(ext_vert, ext_faces).clip_box(clip_bounds, invert=False)
    else:
        ext_mesh = None

    return bounded_mesh, ext_mesh


def _poly2pyvista_old(poly, view):
    """Transform a PolyLib 3D Polyhedron into a PyVista polyhedron.

    poly is the bounded polyhedron (with bounding box constraints added)
    view is the _LBL_view object containing the original unbounded polyhedron
        and its vertices/rays/lines
    """
    poly_unbounded = view.poly_convex_hull
    vrl = view.vrl

    # vertices (of the bounded poly): as the list of tuples of FP coordinates
    vertices, _, _ = _get_vertices(poly)
    if vertices.size == 0:
        return None

    # build faces: as the flat list of faces
    # [num_vertices, vertex0, vertex1..., num_vertices2, vertex2, vertex3...]
    faces = build_poly_faces(vertices, poly, view.poly_convex_hull)


    if faces:
        # # It's not so nice (not visible enough...):
        # # add lines around vertices: in the directions of + ray and +- line.
        # infinite_directions = []
        # for v in vertices:
        #     for r in vrl[1]:
        #         # rays
        #         infinite_directions.append(
        #             pv.Line((v[0], v[1], v[2]),
        #                     (v[0]+r[0], v[1]+r[1], v[2]+r[2]))
        #         )
        #     for l in vrl[2]:
        #         # lines
        #         infinite_directions.append(
        #             pv.Line((v[0], v[1], v[2]),
        #                     (v[0]+l[0], v[1]+l[1], v[2]+l[2]))
        #         )
        #         infinite_directions.append(
        #             pv.Line((v[0], v[1], v[2]),
        #                     (v[0]-l[0], v[1]-l[1], v[2]-l[2]))
        #         )

        # try using pyvista's clip box:
        # if vrl[1].size > 0 or vrl[2].size > 0:
        #     # unbounded polyhedron, clip it to a box:
        #     bbox = view._bbox + np.array([[1, 1, 1], [-1, -1, -1]], dtype=float)
        #     hbbox = view._bbox_hard
        #     # build a box from the constraints
        #     box = pv.Box(bounds=(
        #             min(bbox[0, 0], hbbox[0, 0]), max(bbox[1, 0], hbbox[1, 0]),
        #             min(bbox[0, 1], hbbox[0, 1]), max(bbox[1, 1], hbbox[1, 1]),
        #             min(bbox[0, 2], hbbox[0, 2]), max(bbox[1, 2], hbbox[1, 2])
        #         ))
        #     return pv.PolyData(vertices, faces).clip_box(box.bounds, invert=False)

        return pv.PolyData(vertices, faces)


def build_poly_faces(vertices, bounded_poly, unbounded_poly):
    """
    Build the pyvista-type flat list of faces from a polyhedron,
    and its unbounded version (or the same one in the bounded case) - do not
    build the faces on the unbounded facets.

    Vertices must be the vertices (np array of floats) of the bounded
    polyhedron.

    Return a flat list of [number of faces + face numbers].
    """
    # [num_vertices, vertex0, vertex1..., num_vertices2, vertex2, vertex3...]
    faces = []
    dim = unbounded_poly.dimension
    # constraints from the unbounded polyhedron, rays from the bounded one.
    constraint = unbounded_poly.constraint

    ray = bounded_poly.ray
    # scan constraints to build faces:
    for c in range(unbounded_poly.nbconstraints):
        # ignore the constraints from the bounding box to draw an open
        # polyhedron if unbounded.

        normal = tuple(constraint[c, d+1] for d in range(dim))
        face = []
        for r in range(bounded_poly.nbrays):
            # Do not numpy-ize this, we want exact integer computation.
            sat = sum(constraint[c, d+1]*ray[r, d+1] for d in range(dim+1))
            # add ray r if it saturates constraint c
            if sat == 0:
                face.append(r)
        if len(face) >= 3:
            order = _order_faces(vertices[face], normal)
            new_face = [face[i] for i in order]
            faces.extend([len(new_face)] + new_face)
    return faces


def _order_faces(vertices, normal):
    """Order coplanar 3D vertices cyclically."""
    normal = np.asarray(normal, dtype=float)
    # Normalize normal
    normal /= np.linalg.norm(normal)
    if len(vertices) == 3:
        order = np.array([0,1,2])
    else:
        # Build an orthonormal basis (u,v,n): choose a vector not parallel to n
        if abs(normal[0]) < 0.9:
            tmp = np.array([1., 0., 0.])
        else:
            tmp = np.array([0., 1., 0.])
        u = np.cross(normal, tmp)
        u /= np.linalg.norm(u)
        v = np.cross(normal, u)

        # Project points onto the face plane
        center = vertices.mean(axis=0)
        centered = vertices - center
        pts2d = np.column_stack((centered @ u, centered @ v))

        # Convex hull in 2D
        hull = spatial.ConvexHull(pts2d)
        order = hull.vertices

    # Fix orientation
    p0, p1, p2 = vertices[order[:3]]
    face_normal = np.cross(p1 - p0, p2 - p0)
    if np.dot(face_normal, normal) < 0:
        order = order[::-1]
    return order


def _get_vertices(poly):
    """Return the vertices/rays/lines of poly as lists of np arrays of floats.

    rays and lines are normalized to unit length.
    """
    vertices = []
    rays = []
    lines = []

    dim = poly.dimension
    poly_ray = poly.ray
    for v in range(poly.nbrays):
        if poly_ray[v, 0] == 0:
            # line
            l = np.asarray([poly_ray[v, x+1] for x in range(dim)], dtype=float)
            lines.append(l / np.linalg.norm(l))
        else:
            v_div = poly_ray[v, dim + 1]
            if v_div == 0:
                # ray
                r = np.asarray([poly_ray[v, x+1] for x in range(dim)],
                               dtype=float)
                rays.append(r / np.linalg.norm(r))
            else:
                # vertex
                vertices.append(np.asarray(
                    [poly_ray[v, x+1]/v_div for x in range(dim)],
                    dtype=float))

    return (
        np.asarray(vertices).reshape(-1, dim),
        np.asarray(rays    ).reshape(-1, dim),
        np.asarray(lines   ).reshape(-1, dim),
    )


def _lat3D(node_lat):
    """Change a Lattice to be a 3D representation/projection.

    - if lower than 3D -> set the plane z=0 (and y=0 if 1D)
    - if greater than 3D -> project out extra dimensions (TODO: could be improved)
    """
    if node_lat.nbrows == 4:
        # 3D is ok
        return node_lat
    else:
        # extend node_lat to be a 3D projection!
        # - if larger than 3D: project out extra dimensions
        # - if smaller than 3D: set z=0 (and y=0 if 1D)
        lat = pl.matrix_alloc(4, node_lat.nbcolumns)
        for i in range(min(3, node_lat.nbrows - 1)):
            for j in range(node_lat.nbcolumns):
                lat[i, j] = node_lat[i, j]
        lat[3, lat.nbcolumns - 1] = 1
        return lat
