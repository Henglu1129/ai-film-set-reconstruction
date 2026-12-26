"""Stream a take's world-space parts through swept sphere checks. See ensemble-blocking.md.

No DCC dependencies. Reports candidate contacts, never changes motion or decides intent.
"""
import argparse
import json
import math
import sys


def link(a, b, radius, count):
    """Conservative sphere chain for a capsule. Keep count stable throughout the shot."""
    if count < 2 or radius <= 0:
        raise ValueError("A link needs two or more samples and a positive radius")
    r = math.hypot(radius, math.dist(a, b) / (2 * (count - 1)))
    for j in range(count):
        yield [x + (y - x) * j / (count - 1) for x, y in zip(a, b)] + [r]


def nearest(a, b, lo=(0, 0, 0), hi=(0, 0, 0)):
    """Minimum Euclidean distance from a linear segment to a closed AABB or the origin."""
    d = [y - x for x, y in zip(a, b)]
    if lo == hi:
        q = [v - x for x, v in zip(a, lo)]
        den = sum(x*x for x in d)
        u = max(0., min(1., sum(x*y for x, y in zip(q, d))/den)) if den else 0.
        return math.sqrt(sum((x*u-y)**2 for x, y in zip(d, q))), u
    # Break at all changes in the set of active box faces. Each piece is quadratic.
    times = {0., 1.}
    for x, dx, l, h in zip(a, d, lo, hi):
        if dx:
            times.update(u for edge in (l, h) if 0 < (u := (edge-x)/dx) < 1)
    best = (math.inf, 0.)
    times = sorted(times)
    for left, right in zip(times, times[1:]):
        den = num = 0.
        for x, dx, l, h in zip(a, d, lo, hi):
            probe = x + dx * (left + right) / 2
            if not l <= probe <= h:
                den += dx * dx
                num += dx * ((l if probe < l else h) - x)
        u = min(right, max(left, num/den)) if den else left
        ss = sum(max(l-x-dx*u, x+dx*u-h, 0.)**2 for x, dx, l, h in zip(a, d, lo, hi))
        best = min(best, (math.sqrt(ss), u))
    return best


def vector(v, size):
    if not isinstance(v, (list, tuple)) or len(v) != size or not all(type(x) in (int, float) and math.isfinite(x) for x in v):
        raise ValueError("Expected %d finite numbers" % size)


def contacts(prev, cur, boxes, margin=0.):
    """Sweep and prune by X, reject disjoint Y/Z intervals, then compute closest approach."""
    items = []
    for name, val in cur.items():
        a = prev.get(name, val)
        r = max(a[3], val[3])
        lo = [min(x, y)-r-margin for x, y in zip(a[:3], val)]
        hi = [max(x, y)+r+margin for x, y in zip(a[:3], val)]
        items.append((lo, hi, name, (a[:3], val[:3], r)))
    for name, box in boxes.items():
        items.append((box[:3], box[3:], name, None))
    active = []
    for current in sorted(items, key=lambda item: item[0][0]):
        lo, hi, name, sphere = current
        active = [q for q in active if q[1][0] >= lo[0]]
        for q in active:
            l, h, other, second = q
            if sphere is None and second is None:
                continue
            if l[1] > hi[1] or h[1] < lo[1] or l[2] > hi[2] or h[2] < lo[2]:
                continue
            if sphere and second:
                if name.split('/', 1)[0] == other.split('/', 1)[0]:
                    continue
                a, b, r = sphere
                x, y, s = second
                dist, u = nearest([i-j for i, j in zip(a, x)], [i-j for i, j in zip(b, y)])
                gap = dist - r - s
            else:
                a, b, r = sphere or second
                dist, u = nearest(a, b, *( (l, h) if sphere else (lo, hi) ))
                gap = dist - r
            # New parts only exist at the end of the interval. Recheck that instant.
            if sphere and second and (name not in prev or other not in prev):
                gap = math.dist(sphere[1], second[1]) - sphere[2] - second[2]
                u = 1.
            if gap <= margin + 1e-9:
                yield name, other, u, gap
        active.append(current)


def audit(rows, boxes, margin=0.):
    if not math.isfinite(margin) or margin < 0:
        raise ValueError("Margin must be finite and nonnegative")
    for name, box in boxes.items():
        vector(box, 6)
        if any(x > y for x, y in zip(box[:3], box[3:])):
            raise ValueError("Reversed bounds for " + name)
    last = None
    for row in rows:
        f, take, cur = row['f'], row['take'], row['parts']
        if type(f) is not int or not isinstance(cur, dict) or not cur:
            raise ValueError("Supply a frame number and nonempty parts")
        for name, v in cur.items():
            vector(v, 4)
            if not all(name.partition('/')) or v[3] <= 0 or name in boxes:
                raise ValueError("Invalid part " + name)
        owners = {k.split('/', 1)[0] for k in cur}
        views = row.get('submitted', {})
        if 'submitted' in row:
            if ('roster' not in row or not isinstance(views, dict) or 'world' in views
                    or not {'observer', 'top'}.issubset(views)):
                raise ValueError("Require roster, observer and top. World is reserved (frame %s)" % f)
        if 'roster' in row:
            expected = row['roster']
            if (not isinstance(expected, list) or not all(isinstance(i, str) for i in expected)
                    or len(set(expected)) != len(expected)):
                raise ValueError("Expected unique roster IDs at frame %s" % f)
            for view, ids in {'world': list(owners), **views}.items():
                if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
                    raise ValueError("Expected list of submitted IDs at frame %s" % f)
                if set(ids) != set(expected) or len(ids) != len(expected):
                    yield dict(issue='roster', take=take, f=f, view=view,
                               missing=sorted(set(expected)-set(ids)), extra=sorted(set(ids)-set(expected)),
                               duplicates=sorted({i for i in ids if ids.count(i)>1}))
        continuous = last is not None and last['take'] == take
        prev = last['parts'] if continuous else cur
        start = last['f'] if continuous else f
        if continuous:
            if f != start + 1:
                raise ValueError("Missing or unordered frames within take %s at %s" % (take, f))
            old = {k.split('/', 1)[0] for k in prev}
            if (owners-old != set(row.get('enter', [])) or old-owners != set(row.get('exit', []))):
                yield dict(issue='lifetime', take=take, f=f, appeared=sorted(owners-old), lost=sorted(old-owners))
            common = old & owners
            changed = [k for k in set(prev)^set(cur) if k.split('/', 1)[0] in common]
            if changed:
                yield dict(issue='parts', take=take, f=f, changed=sorted(changed))
        for a, b, u, gap in contacts(prev, cur, boxes, margin):
            if (a in cur and a not in prev) or (b in cur and b not in prev):
                u = 1.
            yield dict(issue='clearance', take=take, first=start, f=f, u=round(u if start != f else 0., 6),
                       a=a, b=b, gap_m=round(gap, 6))
        last = row
    if last is None:
        raise ValueError("Empty motion stream")


def self_test():
    def frame(f, x, take=1):
        return dict(f=f, take=take, parts={'A/body':[x, 0, 1, .2], 'OP/hip':[-x, 0, 1, .2]})
    left, right = frame(0, -1), frame(1, 1)
    hit, = audit([left, right], {})
    assert hit['u'] == .5 and hit['gap_m'] == -.4
    assert not list(audit([left, frame(1, 1, 2)], {}))
    box = {'desk':[-.15, -.4, 0, .15, .4, .75]}
    assert len(list(audit([left, right], box, .051))) == 3
    assert len(list(audit([left, right], box))) == 1
    assert abs(nearest((-1, 2, 2), (3, 2, 2), [0, 0, 0], [1, 1, 1])[0]-math.sqrt(2)) < 1e-8
    bad = dict(left, roster=['A','OP'], submitted={'observer':['A','A'], 'top':['A','OP']})
    assert next(audit([bad], {}))['missing'] == ['OP']
    assert next(audit([left, dict(right, parts={'A/body':right['parts']['A/body']})], {}))['issue']=='lifetime'
    same_count = dict(left, roster=['A','OP'], submitted={'observer':['A','B'], 'top':['A','OP']})
    error, = audit([same_count], {})
    assert error['missing'] == ['OP'] and error['extra'] == ['B']
    scarce = dict(left, parts={'A/body':left['parts']['A/body']})
    assert not list(audit([scarce, dict(left, f=1, enter=['OP'])], {}))
    renamed = dict(left, f=1, parts={'A/hand': left['parts']['A/body'], 'OP/hip': left['parts']['OP/hip']})
    assert next(audit([left, renamed], {}))['issue'] == 'parts'
    # A slim rod crosses a post between samples while the rest of the rig stays clear.
    wall = {'post':[-.02,-.2,.5,.02,.2,1.1]}
    rod = lambda f, x: dict(take=1, f=f, parts={'RIG/tip':[x,0,1,.04]})
    hit, = audit([rod(0,-2),rod(1,2)],wall)
    assert .49 < hit['u'] < .51 and hit['gap_m'] == -.04
    assert len(list(link((0, 0, 0), (0, 0, 1), .1, 4))) == 4
    print("blocking_audit OK")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frames', nargs='?')
    parser.add_argument('--boxes')
    parser.add_argument('--margin', type=float, default=0.)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.frames:
        fixed = {}
        if args.boxes:
            with open(args.boxes, encoding='utf-8-sig') as fp:
                fixed = json.load(fp)
        with open(args.frames, encoding='utf-8-sig') as fp:
            events = audit((json.loads(line) for line in fp if line.strip()), fixed, args.margin)
            n = 0
            for event in events:
                print(json.dumps(event, ensure_ascii=False))
                n += 1
            print(n, "candidates", file=sys.stderr)
            sys.exit(int(n > 0))
    else:
        parser.error("Supply a JSONL file or --self-test")
