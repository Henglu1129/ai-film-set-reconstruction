"""Check frame order, tally and pinhole projections. See references/multiview.md."""
import argparse
import json
import math
import sys

def require(ok, detail):
    if not ok:
        raise ValueError(detail)

def projection(matrix, point):
    require(len(matrix) == 3 and all(len(row) == 4 for row in matrix), "need a 3x4 matrix")
    require(len(point) == 3, "need a world-space 3-vector")
    x, y, z = (sum(a*b for a, b in zip(row, [*point, 1])) for row in matrix)
    require(z > 0, "point behind camera")
    return (x/z, y/z)

def check_frame(record, index, names, tol, margin):
    require(record["frame"] == index, "frame gap or duplicate")
    views = record["views"]
    require(set(views) == names, "missing or extra view")
    active = record["edit"]
    require(active in names and record["tally"] == [active] and
            record["gold"] == [active], "edit/monitor/cone mismatch")
    width, height = record["size"]
    for name, view in views.items():
        points, drawn = view["world"], view["drawn"]
        require(len(points) == len(drawn) == 5, name + ": need apex and four corners")
        w, h = view["size"]
        require(min(w, h) > 0, name + ": empty view")
        # The projective camera must annihilate its optical center.
        for row in view["camera"]:
            offset = sum(a*b for a,b in zip(row, [*points[0],1]))
            require(abs(offset) <= 1e-5*math.hypot(*row[:3]), name + ": apex off lens")
        for p, expected in zip(points[1:], [(0,0),(w,0),(w,h),(0,h)]):
            require(math.dist(projection(view["camera"],p),expected) <= tol,
                    name + ": corner misses monitor")
        for p, xy in zip(points, drawn):
            require(math.dist(projection(record["overview"],p),xy) <= tol,
                    name + ": overlay drift")
            x,y = xy
            require(margin <= x <= width-margin and margin <= y <= height-margin,
                    name + ": clipped overlay")
        vectors = [(x-drawn[0][0], y-drawn[0][1]) for x,y in drawn[1:]]
        for i,(x,y) in enumerate(vectors):
            require(math.hypot(x,y) > tol, name + ": collapsed ray")
            for a,b in vectors[:i]:
                require(x*a+y*b <= 0 or abs(x*b-y*a) > tol*max(math.hypot(x,y),math.hypot(a,b)),
                        name + ": overlapping rays")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("jsonl", help="one frame per line, or - for stdin")
    ap.add_argument("--views", required=True, help="comma-separated channel IDs")
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--tol", type=float, default=0.75, help="pixel tolerance")
    ap.add_argument("--margin", type=float, default=3, help="overview safe margin in pixels")
    args = ap.parse_args()
    names = set(args.views.split(","))
    if args.frames < 1 or args.tol <= 0 or args.margin < 0 or "" in names:
        ap.error("invalid frame count, view list or pixel limits")
    count = 0
    with (sys.stdin if args.jsonl == "-" else open(args.jsonl, encoding="utf8")) as src:
        try:
            for line in src:
                check_frame(json.loads(line), count, names, args.tol, args.margin)
                count += 1
            require(count == args.frames, "unexpected frame count")
        except (KeyError, ValueError, TypeError, IndexError) as exc:
            sys.exit(f"frame {count}: {exc}")
    print(f"OK: {count} frames, {count*len(names)} views")

if __name__ == "__main__":
    main()
