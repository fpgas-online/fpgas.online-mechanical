"""Shaded pictures of solids, drawn the same way on every machine.

A picture of a solid model is usually a screenshot of a viewport, and a
viewport is a GPU: which one, which driver, which antialiasing, and the
picture comes out different on the next machine, so it can never be
checked the way every sheet here is checked, byte for byte against a
fresh render.  This draws without one.  Each solid is meshed by
OpenCascade at a fixed deflection, single-threaded; every triangle is
projected orthographically onto the page, lit flat from one fixed
direction, and painted into a depth buffer in numpy, nearest wins; then
the visible edges, which OpenCascade's hidden-line algorithm has already
found for the SVG the same view is exported as, are drawn over the
shading in a dark line, so that two parts of one colour still part.
Nothing in that depends on anything but the geometry and the numbers
below, and two runs give the same bytes -- which the export that uses
this proves by building twice.

The page is the one the SVG exporter laid out: the same width, height and
scale, read off the SVG, so that the edges land on the shading exactly.
"""

from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np

#: How finely a solid is meshed: the most a chord may lie off the surface,
#: in millimetres, and the most an edge may turn between facets, in
#: radians.  Absolute, so a part's mesh does not depend on its size.
LINEAR_DEFLECTION = 0.05
ANGULAR_DEFLECTION = 0.3

#: One fixed light, in the page's frame: from the upper left and in front
#: of the viewer, so that a top face is bright, a side face darker, and
#: nothing is black.  Flat shading, ambient plus Lambert.
LIGHT = (-0.4, 0.5, 0.75)
AMBIENT = 0.35

#: The visible edges over the shading: dark, not black, so that the pins'
#: gold is not swallowed by their outlines; two pixels, since the pictures
#: are drawn at 2400 pixels and more across.
EDGE_RGB = (40, 40, 40)
EDGE_WIDTH = 2

SVG_SIZE = re.compile(r'width="([\d.]+)"\s+height="([\d.]+)"')
SVG_TRANSFORM = re.compile(r"scale\(([-\d.e]+), -([-\d.e]+)\)\s+translate\(([-\d.e]+),([-\d.e]+)\)")
SVG_PATH = re.compile(r'<path d="([^"]+)" />')


def tessellate(shape) -> tuple[np.ndarray, np.ndarray]:
    """*shape*'s mesh: vertices (n, 3) and triangles (m, 3) into them.

    Every face is meshed in place, single-threaded, at the fixed
    deflections, and the triangles of a reversed face are turned so that
    each triangle's winding gives the solid's outward normal.
    """
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS

    BRepMesh_IncrementalMesh(shape.wrapped, LINEAR_DEFLECTION, False, ANGULAR_DEFLECTION, False)
    verts: list[tuple[float, float, float]] = []
    tris: list[tuple[int, int, int]] = []
    walker = TopExp_Explorer(shape.wrapped, TopAbs_FACE)
    while walker.More():
        face = TopoDS.Face_s(walker.Current())
        loc = TopLoc_Location()
        mesh = BRep_Tool.Triangulation_s(face, loc)
        walker.Next()
        if mesh is None:
            continue
        trsf = loc.Transformation()
        base = len(verts)
        for i in range(1, mesh.NbNodes() + 1):
            p = mesh.Node(i).Transformed(trsf)
            verts.append((p.X(), p.Y(), p.Z()))
        reversed_ = face.Orientation() == TopAbs_REVERSED
        for i in range(1, mesh.NbTriangles() + 1):
            t = mesh.Triangle(i)
            a, b, c = t.Value(1), t.Value(2), t.Value(3)
            if reversed_:
                a, c = c, a
            tris.append((base + a - 1, base + b - 1, base + c - 1))
    if not tris:
        raise SystemExit("a solid meshed to no triangles")
    return np.array(verts, dtype=np.float64), np.array(tris, dtype=np.int64)


class Page:
    """The SVG exporter's page: its pixel size and its map from the page's
    own coordinates (what the projection gives) to pixels."""

    def __init__(self, svg_text: str):
        size = SVG_SIZE.search(svg_text)
        transform = SVG_TRANSFORM.search(svg_text)
        if not size or not transform:
            raise SystemExit("not the SVG cadquery's exporter writes: no size or transform")
        self.width = int(round(float(size.group(1))))
        self.height = int(round(float(size.group(2))))
        self.scale = float(transform.group(1))
        self.tx = float(transform.group(3))
        self.ty = float(transform.group(4))
        self.edges = [self._points(d) for d in SVG_PATH.findall(svg_text)]

    @staticmethod
    def _points(d: str) -> list[tuple[float, float]]:
        return [(float(x), float(y)) for x, y in re.findall(r"[ML]([-\d.e]+),([-\d.e]+)", d)]

    def to_pixels(self, x, y):
        """Page coordinates to pixels; the exporter flips Y, so does this."""
        return self.scale * (x + self.tx), -self.scale * (y + self.ty)


def shade(verts: np.ndarray, tris: np.ndarray, rgb, right, up, toward):
    """Each triangle's pixel-free page corners, depth, and lit colour.

    Triangles facing away from the viewer are dropped: a closed solid
    shows only its front, and a back face lying in the plane of another
    part's front face would otherwise fight it for the pixel.
    """
    r, u, d = (np.array(v, dtype=np.float64) for v in (right, up, toward))

    def dot(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        # Written out, not ``a @ b``: a matrix product goes to whichever
        # BLAS kernel the machine has, and a kernel that fuses its
        # multiply-adds can differ in the last bit, which is a pixel.
        return a[:, 0] * b[0] + a[:, 1] * b[1] + a[:, 2] * b[2]

    page = np.stack([dot(verts, r), dot(verts, u)], axis=1)      # (n, 2)
    depth = dot(verts, d)                                         # (n,)
    p0, p1, p2 = (verts[tris[:, k]] for k in range(3))
    n = np.cross(p1 - p0, p2 - p0)
    length = np.sqrt(n[:, 0] ** 2 + n[:, 1] ** 2 + n[:, 2] ** 2)
    keep = length > 1e-12
    n = n[keep] / length[keep][:, None]
    tris = tris[keep]
    front = dot(n, d) > 1e-9
    n, tris = n[front], tris[front]
    light = np.array(LIGHT, dtype=np.float64)
    light /= math.sqrt(float(light[0] ** 2 + light[1] ** 2 + light[2] ** 2))
    # The light is given in the page's frame; the normals are in the
    # model's, so take the light into the model's frame.
    light_model = light[0] * r + light[1] * u + light[2] * d
    lambert = np.clip(dot(n, light_model), 0.0, 1.0)
    shade_ = AMBIENT + (1.0 - AMBIENT) * lambert
    colour = np.clip(np.round(np.outer(shade_, np.array(rgb) * 255.0)), 0, 255).astype(np.uint8)
    return page[tris], depth[tris], colour


def paint(image: np.ndarray, zbuf: np.ndarray, page: Page, corners, depth, colour) -> None:
    """Paint triangles into *image* where they are nearer than *zbuf*."""
    h, w = zbuf.shape
    for (pts, z, c) in zip(corners, depth, colour):
        xs, ys = page.to_pixels(pts[:, 0], pts[:, 1])
        x0, x1 = int(math.floor(xs.min())), int(math.ceil(xs.max()))
        y0, y1 = int(math.floor(ys.min())), int(math.ceil(ys.max()))
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, w - 1), min(y1, h - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = zip(xs, ys)
        area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(area) < 1e-12:
            continue
        w0 = ((bx - gx) * (cy - gy) - (by - gy) * (cx - gx)) / area
        w1 = ((cx - gx) * (ay - gy) - (cy - gy) * (ax - gx)) / area
        w2 = 1.0 - w0 - w1
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not inside.any():
            continue
        zi = w0 * z[0] + w1 * z[1] + w2 * z[2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        hit = inside & (zi > sub)
        sub[hit] = zi[hit]
        image[y0:y1 + 1, x0:x1 + 1][hit] = c


def draw_edges(image: np.ndarray, page: Page):
    """The SVG's visible edges over the shading, as a Pillow image."""
    from PIL import Image, ImageDraw
    img = Image.fromarray(image, "RGB")
    pen = ImageDraw.Draw(img)
    for pts in page.edges:
        if len(pts) < 2:
            continue
        pixels = [page.to_pixels(x, y) for x, y in pts]
        pen.line(pixels, fill=EDGE_RGB, width=EDGE_WIDTH)
    return img


def render(solids, svg: Path, right, up, toward, out: Path) -> Path:
    """Draw *solids*, each ``(shape, rgb)``, as seen in *svg*, to *out*.

    *right*, *up* and *toward* are the page's axes in the model's frame:
    what the SVG's projection used, so that the two agree.
    """
    page = Page(svg.read_text())
    image = np.full((page.height, page.width, 3), 255, dtype=np.uint8)
    zbuf = np.full((page.height, page.width), -np.inf, dtype=np.float64)
    for shape, rgb in solids:
        verts, tris = tessellate(shape)
        corners, depth, colour = shade(verts, tris, rgb, right, up, toward)
        paint(image, zbuf, page, corners, depth, colour)
    draw_edges(image, page).save(str(out), format="PNG", optimize=False)
    return out
