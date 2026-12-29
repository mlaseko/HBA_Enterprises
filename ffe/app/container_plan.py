"""The container plan of the Orders page's Packing tab: which containers the confirmed orders would travel in and what goes in
each, from the figures packing_plan.board() gathers (packing lists, else the shop's or the designer's estimates).

- Small orders (SMALL_CBM or less, smallest first, while the LCL share stays under the project's LCL point) go LCL: they are
  usually ready long before the big ones and need not wait for a container.
- The rest is the container load. Every mix of the project's containers (lists.containers) up to MAX_CONTAINERS is tried,
  alone or with a remainder sent LCL; each is filled for real (orders kept whole, split by product when the project allows it
  and an order does not fit whole; heavy and light balanced; orders with a ready date fill the first container first) and
  the options are ranked by the freight prices (Lists page: a price per container, LCL per CBM) when every price used is
  known, else by the space paid for (LCL counted double).
- Products without figures are allowed for at the m³ and kg per CNY of the products that have them (`allowance`).
- The designer can pin an order to LCL or to a container of the plan (Order.plan_slot); Create shipments turns the chosen
  option into planned shipments (Order.shipment_id), which the orders' boxes join (packing_list.apply)."""
from __future__ import annotations

import itertools
import re
from dataclasses import dataclass, field

from . import lists

SMALL_CBM = 3.0  # an order this small goes LCL with the other small ones
MAX_CONTAINERS = 4
LCL_SHARE = 1 / 12  # without prices: one m³ of LCL costs about this much of the smallest container
HEAVY_KG_PER_CBM = 700  # tiles, stone: load first, on the floor
FRAGILE_RE = re.compile(r"glass|mirror|window|screen|balustrade|sliding door|worktop", re.I)


@dataclass
class Piece:
    """What is placed: a whole order, or one product of it (split)."""
    row: dict
    cbm: float
    kg: float
    names: list[str]
    whole: bool = True

    @property
    def ov(self):
        return self.row["ov"]

    @property
    def guess(self) -> bool:  # some of it is the allowance for products without figures
        return any(n.startswith("allowance for") for n in self.names)


@dataclass
class Box:
    """One container of an option, as it is filled."""
    mode: str
    cap: float
    cap_kg: float
    rate: float
    pieces: list[Piece] = field(default_factory=list)

    @property
    def cbm(self) -> float:
        return round(sum(x.cbm for x in self.pieces), 2)

    @property
    def kg(self) -> float:
        return round(sum(x.kg for x in self.pieces), 1)

    def room(self, pc: Piece) -> bool:
        return self.cbm + pc.cbm <= self.cap + 1e-6 and (not self.cap_kg or self.kg + pc.kg <= self.cap_kg + 1e-6)

    def slack(self, pc: Piece) -> float:  # how empty it stays, by its tighter measure, once the piece is in
        v = (self.cap - self.cbm - pc.cbm) / self.cap if self.cap else 0
        w = (self.cap_kg - self.kg - pc.kg) / self.cap_kg if self.cap_kg else v
        return min(v, w)

    @property
    def pct(self) -> int:
        return round(100 * self.cbm / self.cap) if self.cap else 0

    @property
    def pct_kg(self) -> int | None:
        return round(100 * self.kg / self.cap_kg) if self.cap_kg else None


def rough_cost(cap: float, smallest: float) -> float:
    """Without prices: what a container costs next to the smallest one (a 40ft about 1.4 times a 20ft)."""
    return 0.6 + 0.4 * cap / smallest if smallest else 1.0


def _orders(board: dict, allow: bool = True) -> tuple[list[dict], dict]:
    """Each confirmed order with its pieces and its allowance for products without figures."""
    known_cbm = sum(x["cbm"] for r in board["rows"] for x in r["parts"])
    known_kg = sum(x["kg"] for r in board["rows"] for x in r["parts"])
    known_val = sum(x["value"] for r in board["rows"] for x in r["parts"])
    per_cbm = known_cbm / known_val if known_val else 0.0
    per_kg = known_kg / known_val if known_val else 0.0
    out, al_cbm, al_kg, al_n = [], 0.0, 0.0, 0
    for r in board["rows"]:
        parts = [dict(x) for x in r["parts"] if x["cbm"] or x["kg"]]
        if allow and r["unknown_value"] and per_cbm:
            n = len([u for u in r["unknown"] if u["spec"] is None])
            c, k = r["unknown_value"] * per_cbm, r["unknown_value"] * per_kg
            parts.append(dict(name=f"allowance for {n} product{'s' if n != 1 else ''} without figures", cbm=c, kg=k, value=r["unknown_value"], allowance=True))
            al_cbm, al_kg, al_n = al_cbm + c, al_kg + k, al_n + n
        if not parts:
            continue
        out.append(dict(row=r, parts=parts, cbm=sum(x["cbm"] for x in parts), kg=sum(x["kg"] for x in parts), slot=r["ov"].o.plan_slot or ""))
    return out, dict(cbm=round(al_cbm, 2), kg=round(al_kg, 1), products=al_n, per_cbm=per_cbm)


def _whole(o: dict) -> Piece:
    return Piece(o["row"], o["cbm"], o["kg"], [x["name"] for x in o["parts"]], True)


def _fill(orders: list[dict], combo: list[tuple], split: bool, lcl_room: float) -> dict:
    """Fill the containers of one option. lcl_room = how much may still go LCL as a remainder (0 = none)."""
    boxes = [Box(m, c, k, r) for m, c, k, r in combo]
    lcl, over = [], []
    lcl_cbm = 0.0
    pinned = [o for o in orders if o["slot"].startswith("c") and o["slot"][1:].isdigit()]
    rest = [o for o in orders if o not in pinned]
    dated = sorted([o for o in rest if o["row"]["ov"].o.ready_date], key=lambda o: (o["row"]["ov"].o.ready_date, -o["cbm"]))
    undated = sorted([o for o in rest if not o["row"]["ov"].o.ready_date], key=lambda o: -o["cbm"])
    for o in pinned:
        i = int(o["slot"][1:]) - 1
        if 0 <= i < len(boxes):
            boxes[i].pieces.append(_whole(o))
        else:
            undated.insert(0, o)
    for o in dated + undated:
        pc = _whole(o)
        fit = [b for b in boxes if b.room(pc)]
        if fit:
            (fit[0] if o in dated else max(fit, key=lambda b: b.slack(pc))).pieces.append(pc)
            continue
        if split and len(o["parts"]) > 1:
            for x in sorted(o["parts"], key=lambda x: -x["cbm"]):
                q = Piece(o["row"], x["cbm"], x["kg"], [x["name"]], False)
                fit = [b for b in boxes if b.room(q)]
                if fit:
                    max(fit, key=lambda b: b.slack(q)).pieces.append(q)
                elif lcl_room and lcl_cbm + q.cbm <= lcl_room:
                    lcl.append(q)
                    lcl_cbm += q.cbm
                else:
                    over.append(q)
            continue
        if lcl_room and lcl_cbm + pc.cbm <= lcl_room:
            lcl.append(pc)
            lcl_cbm += pc.cbm
        else:
            over.append(pc)
    return dict(boxes=boxes, lcl=lcl, over=over)


def _label(combo) -> str:
    counts = {}
    for m, *_ in combo:
        counts[m] = counts.get(m, 0) + 1
    return " + ".join(f"{n} × {m}" for m, n in counts.items())


def plan(p, board: dict, opt: int | None = None, split: bool | None = None, allow: bool = True) -> dict:
    split = p.plan_split if split is None else split
    orders, allowance = _orders(board, allow)
    lcl_point = lists.lcl_up_to(p)
    rates, lcl_rate = lists.rates(p), lists.lcl_rate(p)
    kinds = [(m, c, k, rates.get(m, 0.0)) for m, c, k in lists.containers(p) if c > 0]
    # the small orders go LCL first (pinned ones always; pinned to a container never)
    small = sorted([o for o in orders if o["slot"] == "lcl" or (not o["slot"] and o["cbm"] <= SMALL_CBM)],
                   key=lambda o: (o["slot"] != "lcl", o["cbm"]))
    early, early_cbm = [], 0.0
    for o in small:
        if o["slot"] == "lcl" or early_cbm + o["cbm"] <= lcl_point:
            early.append(o)
            early_cbm += o["cbm"]
    load = [o for o in orders if o not in early]
    load_cbm, load_kg = sum(o["cbm"] for o in load), sum(o["kg"] for o in load)
    total_cbm = round(sum(o["cbm"] for o in orders), 2)
    total_kg = round(sum(o["kg"] for o in orders), 1)
    options = []
    if load:
        combos = set()
        for n in range(1, MAX_CONTAINERS + 1):
            for c in itertools.combinations_with_replacement(range(len(kinds)), n):
                combos.add(tuple(sorted(c, key=lambda i: -kinds[i][1])))
        for c in combos:
            combo = [kinds[i] for i in c]
            cap, cap_kg = sum(x[1] for x in combo), sum(x[2] for x in combo)
            room = max(lcl_point - early_cbm, 0.0)  # what may still go LCL beside the small orders
            if load_cbm - cap > room or (all(x[2] for x in combo) and load_kg > cap_kg + 1e-6 and load_cbm <= cap):
                continue
            small_box = min(combo, key=lambda x: x[1])
            if cap - small_box[1] >= load_cbm and (not small_box[2] or cap_kg - small_box[2] >= load_kg):
                continue  # one container of it would travel empty
            f = _fill(load, combo, split, room)
            if f["over"]:
                continue
            options.append(dict(combo=combo, **f))
    elif early:
        options.append(dict(combo=[], boxes=[], lcl=[], over=[]))
    for o in options:
        o["lcl"] = [_whole(x) for x in early] + o["lcl"]
        o["lcl_cbm"] = round(sum(x.cbm for x in o["lcl"]), 2)
        o["lcl_kg"] = round(sum(x.kg for x in o["lcl"]), 1)
        o["label"] = (_label(o["combo"]) + (f" + {o['lcl_cbm']:g} m³ LCL" if o["lcl_cbm"] and o["combo"] else "")) if o["combo"] else f"All LCL · {o['lcl_cbm']:g} m³"
        priced = all(b.rate for b in o["boxes"]) and (lcl_rate or not o["lcl_cbm"])
        o["cost"] = round(sum(b.rate for b in o["boxes"]) + o["lcl_cbm"] * lcl_rate, 2) if priced else None
        o["space"] = round(sum(b.cap for b in o["boxes"]), 1)
        smallest = min((k[1] for k in kinds), default=0)
        o["score"] = round(sum(rough_cost(b.cap, smallest) for b in o["boxes"]) + o["lcl_cbm"] * LCL_SHARE, 3)
        o["n"] = len(o["boxes"])
    full_prices = bool(options) and all(o["cost"] is not None for o in options)
    options.sort(key=lambda o: (o["cost"], o["n"], o["score"]) if full_prices else (o["score"], o["n"]))
    seen, best = set(), []
    for o in options:  # one option per label, the best few
        if o["label"] not in seen:
            seen.add(o["label"])
            best.append(o)
    best = best[:5]
    i = opt if opt is not None and 0 <= opt < len(best) else 0
    chosen = best[i] if best else None
    if chosen:
        for b in chosen["boxes"]:
            b.notes = _notes(b.pieces)
            b.ready = max((x.ov.o.ready_date for x in b.pieces if x.ov.o.ready_date), default=None)
            b.orders = list(dict.fromkeys(x.ov.o.id for x in b.pieces))
    split_orders = {x.ov.o.id for o in ([chosen] if chosen else []) for b in o["boxes"] for x in b.pieces if not x.whole} | \
                   {x.ov.o.id for x in (chosen["lcl"] if chosen else []) if not x.whole}
    return dict(options=best, chosen=chosen, index=i, split=split, allow=allow, priced=full_prices, allowance=allowance,
                total_cbm=total_cbm, total_kg=total_kg, early=[o["row"]["ov"].o.id for o in early], split_orders=split_orders,
                missing_rates=[m for m, c, k, r in kinds if not r], lcl_rate=lcl_rate, orders=orders)


def _notes(pieces: list[Piece]) -> list[str]:
    heavy, fragile = [], []
    for x in pieces:
        if x.cbm and x.kg / x.cbm >= HEAVY_KG_PER_CBM and x.kg >= 300:
            heavy.append(x.ov.ref + (" " + x.names[0] if not x.whole else ""))
        if any(FRAGILE_RE.search(n) for n in x.names):
            fragile.append(x.ov.ref + (" " + x.names[0] if not x.whole else ""))
    out = []
    if heavy:
        out.append("Heavy, load first on the floor: " + ", ".join(dict.fromkeys(heavy)))
    if fragile:
        out.append("Glass or fragile, load upright and last: " + ", ".join(dict.fromkeys(fragile)))
    return out


def slot_of(chosen: dict, order_id: int) -> str:
    """Where the chosen option puts an order: 'lcl', 'c1'… (the container holding most of it), '' when it is not in the plan."""
    best, where = 0.0, ""
    for i, b in enumerate(chosen["boxes"]):
        v = sum(x.cbm for x in b.pieces if x.ov.o.id == order_id)
        if v > best:
            best, where = v, f"c{i + 1}"
    v = sum(x.cbm for x in chosen["lcl"] if x.ov.o.id == order_id)
    return "lcl" if v > best else where


PLAN_NOTE = "From the container plan"


def make_shipments(db, p, chosen: dict) -> tuple[int, int]:
    """The chosen option becomes planned shipments: one per container, one for the LCL share. Shipments an earlier plan made
    that are still in planning go first (their boxes come off, staying where they were). Each order gets the shipment that
    holds most of it (Order.shipment_id) and its boxes still at the shop or the warehouse join it. Returns (shipments, boxes)."""
    from . import shipping
    from .models import Order
    old = [s for s in p.shipments if (s.notes or "").startswith(PLAN_NOTE) and shipping.stage(s) == "Planning"]
    for s in old:
        for c in list(s.cartons):
            c.shipment, c.shipment_id = None, None
        db.flush()
        db.delete(s)
    db.flush()
    for o in p.orders:
        o.shipment_id = None
    made, moved = [], 0
    groups = [(b.mode, b.orders, f"{PLAN_NOTE}: {b.mode}, {b.cbm:g} m³ · {b.kg:g} kg") for b in chosen["boxes"]]
    if chosen["lcl"]:
        groups.append(("LCL", list(dict.fromkeys(x.ov.o.id for x in chosen["lcl"])), f"{PLAN_NOTE}: LCL, {chosen['lcl_cbm']:g} m³ · {chosen['lcl_kg']:g} kg"))
    slots = {}
    for i, b in enumerate(chosen["boxes"]):
        for oid in b.orders:
            slots.setdefault(oid, slot_of(chosen, oid))
    for x in chosen["lcl"]:
        slots.setdefault(x.ov.o.id, slot_of(chosen, x.ov.o.id))
    for i, (mode, oids, note) in enumerate(groups):
        s = shipping.new_shipment(db, p, mode)
        s.notes = note
        made.append(s)
        key = "lcl" if mode == "LCL" and i == len(groups) - 1 and chosen["lcl"] else f"c{i + 1}"
        for oid in oids:
            if slots.get(oid) != key:
                continue
            o = db.get(Order, oid)
            o.shipment_id = s.id
            moved += shipping.put_on(db, s, [c for c in p.cartons if c.order_id == oid and not c.received and
                                            (c.shipment_id is None or c.shipment is None or shipping.stage(c.shipment) == "Planning")])
    db.flush()
    return len(made), moved
