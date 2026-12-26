"""Perspective film gate, mesh topology and checks. Standard Python, world units in metres.

    axes = (right, up, forward)  # world vectors including roll
    intr = (width, height, fx, fy, cx, cy)  # effective image, edge coordinates
    q = corners(center, axes, intr, depth)
    vertices = [center, *q]  # use RIM, RAYS and SIDES below, no duplicate corners
    audit(vertices_from_render, center, axes, intr, project=film_pixels,
          barrel=(point_on_lens_axis, barrel_direction))

project(world_point) returns (x,y) in cropped film pixels, top left origin.
Use an independent projection from the renderer. No observer or subject match
is implied by these tests. Input order is TL TR BR BL after the apex.
"""
from math import dist, isfinite, sqrt
import sys

RIM = ((1, 2), (2, 3), (3, 4), (4, 1))
RAYS = tuple((0, i) for i in range(1, 5))
SIDES = tuple((0, j, i) for i, j in RIM)


def vec(p):
    p = tuple(map(float, p))
    if len(p) != 3 or not all(map(isfinite, p)):
        raise ValueError("expected a finite 3-vector")
    return p


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    i, j, k = b
    return y*k-z*j, z*i-x*k, x*j-y*i


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def basis(axes):
    r, u, d = map(vec, axes)
    if (max(abs(dot(a, a)-1) for a in (r, u, d)) > 1e-5 or
            abs(dot(r, d)) > 1e-5 or dist(cross(r, d), u) > 1e-5):
        raise ValueError("scaled, mirrored or non-orthogonal camera axes")
    return r, u, d


def pixels(intr):
    w, h, fx, fy, cx, cy = intr
    if not all(map(isfinite, intr)) or min(w, h, fx, fy) <= 0:
        raise ValueError("invalid intrinsics")
    return (0, 0), (w, 0), (w, h), (0, h)


def corners(center, axes, intr, depth):
    c = vec(center)
    r, u, d = basis(axes)
    if not isfinite(depth) or depth <= 0:
        raise ValueError("gate must be in front of lens")
    w, h, fx, fy, cx, cy = intr
    return [tuple(c[k]+depth*(d[k]+(x-cx)/fx*r[k]+(cy-y)/fy*u[k])
                  for k in range(3)) for x, y in pixels(intr)]


def audit(vertices, center, axes, intr, *, project=None, barrel=None,
          metres=1e-4, pixel_tol=0.5, axis_tol=1e-4):
    """Raise on mismatch. Tolerances refer to numerical geometry, not creative blocking."""
    c = vec(center)
    r, u, d = basis(axes)
    apex, *q = map(vec, vertices)
    if len(q) != 4 or dist(apex, c) > metres:
        raise ValueError("wrong vertex count or detached apex")
    if barrel is not None:
        p, axis = map(vec, barrel)
        length = sqrt(dot(axis, axis))
        if (not length or dist(tuple(x/length for x in axis), d) > axis_tol or
                sqrt(dot(cross(sub(c, p), d), cross(sub(c, p), d))) > metres):
            raise ValueError("lens axis misses projection center or faces wrong way")
    depths = [dot(sub(v, c), d) for v in q]
    if min(depths) <= 0 or max(depths)-min(depths) > metres:
        raise ValueError("gate behind lens or tilted")
    expected = corners(c, axes, intr, sum(depths)/4)
    if max(dist(a, b) for a, b in zip(q, expected)) > metres:
        raise ValueError("incorrect gate size, direction or corner order")
    if project is not None:
        errors = [dist(tuple(project(v)), xy) for v, xy in zip(q, pixels(intr))]
        if not all(isfinite(e) and e <= pixel_tol for e in errors):
            raise ValueError(f"film corner errors in pixels {errors}")
        return max(errors)


def observer_metrics(vertices, project, width, height):
    """project(p) -> (final pixel x, final pixel y, positive forward depth).
    Return minimum frame margin, edge length, ray length in pixels and
    angular separation between rays in degrees. Cannot detect occlusion.
    """
    from math import atan2, degrees
    p = [vec(project(x)) for x in vertices]
    if len(p) != 5 or min(width, height) <= 0 or min(v[2] for v in p) <= 0:
        raise ValueError("invalid frame or geometry behind observer")
    margin = min(min(x, y, width-x, height-y) for x, y, _ in p)
    def length(edges):
        return min(dist(p[i][:2], p[j][:2]) for i, j in edges)
    angles = sorted(degrees(atan2(y-p[0][1], x-p[0][0])) for x, y, _ in p[1:])
    gap = min(b-a for a, b in zip(angles, angles[1:]+[angles[0]+360]))
    return dict(margin_px=margin, rim_px=length(RIM), ray_px=length(RAYS), gap_deg=gap)


def right_speed(previous, current, right, dt):
    """Signed world velocity along instantaneous camera right, not screen displacement."""
    r = vec(right)
    if not isfinite(dt) or dt <= 0 or abs(dot(r, r)-1) > 1e-5:
        raise ValueError("invalid time step or right vector")
    return dot(sub(vec(current), vec(previous)), r)/dt


def self_test():
    c = (1, 2, 3)
    a = ((1, 0, 0), (0, 0, 1), (0, 1, 0))
    intr = (800, 400, 400, 400, 400, 200)
    v = [c, *corners(c, a, intr, 2)]
    assert v[1:] == [(-1, 4, 4), (3, 4, 4), (3, 4, 2), (-1, 4, 2)]
    audit(v, c, a, intr, project=lambda p: ((p[0]+1)*200, (4-p[2])*200),
          barrel=((1, 3, 3), a[2]))
    for axes in [(a[0], a[2], (0, 0, -1)), (a[1], (-1, 0, 0), a[2])]:
        shift = (*intr[:4], 300, 130)
        audit([c, *corners(c, axes, shift, 3)], c, axes, shift)
    for bad in (lambda: audit([c, *v[:0:-1]], c, a, intr),
                lambda: audit([(0, 0, 0), *v[1:]], c, a, intr),
                lambda: audit(v, c, a, intr, barrel=(c, a[0])),
                lambda: audit(v, c, a, intr, project=lambda p: (1, 2)),
                lambda: corners(c, a, intr, -1),
                lambda: basis(((-1, 0, 0), *a[1:]))):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("bad input accepted")
    def view(p):
        return 100+p[0]*10, 50-p[2]*10, p[1]
    m = observer_metrics(v, view, 200, 100)
    assert m["margin_px"] == 10 and m["rim_px"] == 20 and m["gap_deg"] > 0
    assert observer_metrics(v, view, 120, 100)["margin_px"] < 0
    assert right_speed(c, (2, 2, 3), a[0], .5) == 2
    print("OK: centered, shifted, vertical, roll, handedness, lens, projection, motion")


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit("Run with --self-test or import as a module.")
    self_test()
