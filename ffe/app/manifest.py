"""The shipping manifest of a shipment: a commercial invoice (the goods by category with HS code, quantity, packages, weight,
volume and value in USD) and a packing list (every box with its marks, contents, size and weight), for the forwarder and
customs. Excel (workbook) here, PDF in pdf/shipping.manifest_pdf, both from build().

- Parties: Shipment.shipper / consignee / notify, else the studio (shipper), the client and the project's address
  (consignee), "Same as consignee" (notify). Invoice number: Shipment.invoice_no, else <initials>-SH<number>.
- Values: each room line a box names counts unit price × quantity (CNY, the price its purchase wrote on it), shared equally
  between the boxes naming it; USD at the project's rate. A box naming no line counts no value (a warning says so).
- A box's volume and weight are shared between its categories by value (equally when it has no value).
- HS code: the category's (Lists page), else a suggested 4-digit heading by the category's and products' words, marked as
  suggested: the forwarder or the customs broker confirms it.
- Gross weight only: the net weight is not known (the shops give a box's gross weight)."""
from __future__ import annotations

import io
import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date

from . import lists

# (words, HS heading, description) in order: the first whose word starts a word of the category or the product names wins
HS_SUGGEST = [
    (("tile", "mosaic"), "6907", "Ceramic tiles"),
    (("worktop", "countertop", "quartz", "marble", "granite", "stone"), "6810", "Worktops and articles of stone or quartz"),
    (("toilet", "wc", "basin", "sanitary", "bidet", "urinal", "bathtub"), "6910", "Ceramic sanitary fixtures"),
    (("mixer", "tap", "faucet", "shower", "valve", "drain"), "8481", "Taps, mixers and valves"),
    (("mirror",), "7009", "Glass mirrors"),
    (("window", "door frame", "aluminium", "aluminum"), "7610", "Aluminium windows, doors and frames"),
    (("stair", "balustrade", "railing", "handrail"), "7308", "Stairs and railings of steel and glass"),
    (("chandelier", "light", "lamp", "lighting", "downlight", "spotlight"), "9405", "Lamps and lighting fittings"),
    (("fan",), "8414", "Fans"),
    (("switch", "socket", "electrical", "dimmer"), "8536", "Switches and sockets"),
    (("water treatment", "filter", "ro ", "softener", "purifier"), "8421", "Water filtering and treatment equipment"),
    (("hinge", "handle", "lock", "closer", "hardware", "door stop"), "8302", "Door hardware and fittings"),
    (("curtain", "blind", "drape"), "6303", "Curtains and blinds"),
    (("carpet", "rug"), "5703", "Carpets and rugs"),
    (("wallpaper",), "4814", "Wallpaper"),
    (("gypsum", "ceiling board", "plasterboard"), "6809", "Gypsum boards and articles"),
    (("sofa", "bed", "chair", "table", "wardrobe", "cabinet", "kitchen", "furniture", "vanity", "desk", "shelf"), "9403", "Furniture"),
]


def suggest_hs(*texts: str) -> tuple[str, str]:
    """A suggested HS heading and its description from the words, ('', '') when none fits."""
    low = " " + " ".join(t or "" for t in texts).lower() + " "
    for words, code, desc in HS_SUGGEST:
        if any(re.search(r"[^a-z]" + re.escape(w), low) for w in words):
            return code, desc
    return "", ""


@dataclass
class Box:
    c: object
    marks: str
    order: str
    shop: str
    contents: str
    cats: list[str]
    value: float  # USD


@dataclass
class Line:
    category: str
    hs: str
    hs_suggested: bool
    description: str
    qty: dict = field(default_factory=dict)  # unit -> quantity
    packages: float = 0.0
    kg: float = 0.0
    cbm: float = 0.0
    value: float = 0.0  # USD
    products: list = field(default_factory=list)

    @property
    def qty_text(self) -> str:
        return "; ".join(f"{q:g} {u}".strip() for u, q in self.qty.items() if q)


def parties(p, studio, s) -> dict:
    shipper = s.shipper.strip() or "\n".join(x for x in (studio.studio_name, studio.studio_phone, studio.studio_email) if x)
    consignee = s.consignee.strip() or "\n".join(x for x in (p.client_name, p.address) if x)
    return dict(shipper=shipper, consignee=consignee, notify=s.notify.strip() or "Same as consignee",
                incoterm=s.incoterm.strip() or "FOB", invoice_no=s.invoice_no.strip() or invoice_no(p, s))


def invoice_no(p, s) -> str:
    from .ordering import initials
    return f"{initials(p.name)}-SH{s.number:03d}"


def build(p, studio, s, bx) -> dict:
    """bx: a shipping.Boxes of the project. Returns the manifest: parties, boxes, invoice lines, totals, warnings."""
    from .ordering import ref as order_ref
    from .services import carton_positions
    rate = p.rate or 7.1
    codes = {e.name: (e.code or "").strip() for e in lists.entries(p, "category")}
    cartons = bx.on.get(s.id, [])
    pos = carton_positions(p.cartons)
    per_order = defaultdict(int)
    for c in p.cartons:
        if c.order_id:
            per_order[c.order_id] += 1
    orders = {o.id: o for o in p.orders}
    lines: dict[str, Line] = {}
    boxes, no_value, no_size, no_weight = [], 0, 0, 0
    for c in cartons:
        items = bx.lines_of.get(c.id, [])
        o = orders.get(c.order_id)
        room = c.room.code if c.room else "ALL"
        if o is not None and c.box_no:
            marks = f"{room} · {order_ref(o)} · Box {c.box_no} of {per_order[o.id]}"
        else:
            n, t = pos.get(c.id, (1, 1))
            marks = f"{room} · Box {n} of {t}"
        shares: dict[str, float] = defaultdict(float)  # category -> USD in this box
        qtys: dict[str, dict] = defaultdict(lambda: defaultdict(float))
        names: dict[str, list] = defaultdict(list)
        for i in items:
            k = max(len(bx.boxes_of.get(i.id, [])), 1)
            cat = i.category or "Other"
            shares[cat] += (i.unit_price or 0) * (i.qty or 0) / k / rate
            qtys[cat][i.unit or ""] += (i.qty or 0) / k
            names[cat].append(i.name)
        if not items:
            shares["Goods as described"] = 0.0
            names["Goods as described"].append(c.contents or "")
        value = sum(shares.values())
        if not value:
            no_value += 1
        if not c.cbm:
            no_size += 1
        if not c.weight_kg:
            no_weight += 1
        cats = sorted(shares, key=lambda k: -shares[k])
        boxes.append(Box(c, marks, order_ref(o) if o is not None else "", c.supplier.name if c.supplier else "", c.contents or "", cats, round(value, 2)))
        for cat in cats:
            part = shares[cat] / value if value else 1 / len(cats)
            if cat not in lines:
                code = codes.get(cat, "")
                sug = suggest_hs(cat, *names[cat]) if not code else ("", "")
                lines[cat] = Line(cat, code or sug[0], not code and bool(sug[0]), cat if cat != "Goods as described" else "Goods as described on the packing list")
            ln = lines[cat]
            ln.value += shares[cat]
            ln.kg += (c.weight_kg or 0) * part
            ln.cbm += (c.cbm or 0) * part
            ln.packages += part
            for u, q in qtys[cat].items():
                ln.qty[u] = ln.qty.get(u, 0) + q
            ln.products = list(dict.fromkeys(ln.products + [n for n in names[cat] if n]))
    inv = sorted(lines.values(), key=lambda ln: -ln.value)
    for ln in inv:
        ln.qty = {u: round(q, 2) for u, q in ln.qty.items()}
        ln.value, ln.kg, ln.cbm = round(ln.value, 2), round(ln.kg, 1), round(ln.cbm, 3)
        if ln.products and ln.category != "Goods as described":
            ln.description = f"{ln.category}: " + ", ".join(ln.products[:5]) + (f" and {len(ln.products) - 5} more" if len(ln.products) > 5 else "")
    # whole packages per line (largest remainder), so the column adds up to the boxes
    whole = {id(ln): int(ln.packages) for ln in inv}
    left = len(cartons) - sum(whole.values())
    for ln in sorted(inv, key=lambda ln: -(ln.packages - int(ln.packages)))[:max(left, 0)]:
        whole[id(ln)] += 1
    for ln in inv:
        ln.packages = whole[id(ln)]
    warnings = []
    if no_value:
        warnings.append(f"{no_value} box{'es' if no_value != 1 else ''} name no priced item (contents typed by hand, or no shop chosen): their value counts as nothing.")
    if no_size:
        warnings.append(f"{no_size} box{'es' if no_size != 1 else ''} without a size: the volume leaves them out.")
    if no_weight:
        warnings.append(f"{no_weight} box{'es' if no_weight != 1 else ''} without a weight.")
    if any(ln.hs_suggested for ln in inv):
        warnings.append("HS codes marked * are suggested headings: confirm them with the forwarder or customs broker, then type them on the Lists page.")
    if any(not ln.hs for ln in inv):
        warnings.append("Some lines have no HS code: type one for their category on the Lists page.")
    return dict(parties=parties(p, studio, s), boxes=boxes, lines=inv, count=len(cartons),
                kg=round(sum(c.weight_kg or 0 for c in cartons), 1), cbm=round(sum(c.cbm for c in cartons), 3),
                value=round(sum(ln.value for ln in inv), 2), rate=rate, warnings=warnings, date=date.today())


def workbook(p, studio, s, m: dict) -> bytes:
    """The manifest as Excel: Commercial invoice and Packing list sheets."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from .shipping import name as ship_name
    wb = Workbook()
    bold, grey = Font(bold=True), PatternFill("solid", fgColor="EEEEEE")
    thin = Side(style="thin", color="BBBBBB")
    wrap = Alignment(wrap_text=True, vertical="top")
    pt = m["parties"]

    def head(ws, title, ncols):
        ws.append([title]); ws["A1"].font = Font(bold=True, size=14)
        ws.append([f"{p.name} · {ship_name(s)} · {s.mode}"])
        ws.append([])
        facts = [("Invoice no.", pt["invoice_no"]), ("Date", m["date"].strftime("%d %b %Y")), ("Incoterm", pt["incoterm"]), ("Currency", "USD"),
                 ("Container", s.container_no or "-"), ("Seal", s.seal_no or "-"), ("Bill of lading", s.bl_no or "-"), ("Vessel", s.vessel or "-"),
                 ("Port of loading", s.port_from or "-"), ("Port of discharge", s.port_to or "-"), ("Forwarder", s.forwarder or "-"), ("ETD", s.etd.strftime("%d %b %Y") if s.etd else "-")]
        for k in range(0, len(facts), 2):
            (a, b), (c, d) = facts[k], facts[k + 1]
            ws.append([a, b, "", c, d])
            ws.cell(ws.max_row, 1).font = bold; ws.cell(ws.max_row, 4).font = bold
        ws.append([])
        ws.append(["Shipper", "", "", "Consignee", "", "", "Notify party"])
        r = ws.max_row
        for col in (1, 4, 7):
            ws.cell(r, col).font = bold
        ws.append([pt["shipper"], "", "", pt["consignee"], "", "", pt["notify"]])
        r = ws.max_row
        for col in (1, 4, 7):
            ws.cell(r, col).alignment = wrap
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)
        ws.merge_cells(start_row=r, start_column=7, end_row=r, end_column=max(ncols, 8))
        ws.row_dimensions[r].height = 15 * max(len(x.splitlines()) for x in (pt["shipper"], pt["consignee"], pt["notify"]))
        ws.append([])

    def table(ws, heads, rows, foot, widths):
        ws.append(heads)
        hr = ws.max_row
        for k in range(1, len(heads) + 1):
            cell = ws.cell(hr, k); cell.font = bold; cell.fill = grey; cell.alignment = wrap; cell.border = Border(bottom=thin)
        for row in rows:
            ws.append(row)
            for k in range(1, len(row) + 1):
                ws.cell(ws.max_row, k).alignment = wrap
        ws.append(foot)
        for k in range(1, len(foot) + 1):
            ws.cell(ws.max_row, k).font = bold; ws.cell(ws.max_row, k).border = Border(top=thin)
        for k, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(k)].width = w

    ws = wb.active
    ws.title = "Commercial invoice"
    head(ws, "COMMERCIAL INVOICE", 9)
    table(ws, ["No.", "Description of goods", "HS code", "Quantity", "Packages", "Gross weight kg", "Volume CBM", "Amount USD", "Category"],
          [[k, ln.description, (ln.hs + (" *" if ln.hs_suggested else "")) or "-", ln.qty_text, ln.packages, ln.kg, ln.cbm, ln.value, ln.category]
           for k, ln in enumerate(m["lines"], 1)],
          ["", "Total", "", "", m["count"], m["kg"], m["cbm"], m["value"], ""], [5, 60, 10, 22, 10, 14, 12, 14, 20])
    for row in ws.iter_rows(min_row=1):
        for cell in row:
            if cell.column == 8 and isinstance(cell.value, (int, float)):
                cell.number_format = "#,##0.00"
    ws.append([])
    ws.append([f"Values at {m['rate']:g} CNY per USD, from the prices paid to the shops."])
    for w in m["warnings"]:
        ws.append([w])

    ws = wb.create_sheet("Packing list")
    head(ws, "PACKING LIST", 11)
    table(ws, ["Marks", "Order", "Shop", "Contents", "HS code", "Packages", "L cm", "W cm", "H cm", "CBM", "Gross kg"],
          [[b.marks, b.order, b.shop, b.contents, ", ".join(dict.fromkeys(m_hs(m, k) for k in b.cats if m_hs(m, k))) or "-", 1,
            b.c.length_cm or None, b.c.width_cm or None, b.c.height_cm or None, round(b.c.cbm, 3) if b.c.cbm else None, b.c.weight_kg or None]
           for b in m["boxes"]],
          ["Total", "", "", f"{m['count']} packages", "", m["count"], "", "", "", m["cbm"], m["kg"]],
          [28, 10, 20, 60, 12, 10, 8, 8, 8, 10, 10])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def m_hs(m: dict, cat: str) -> str:
    ln = next((x for x in m["lines"] if x.category == cat), None)
    return (ln.hs + ("*" if ln.hs_suggested else "")) if ln and ln.hs else ""
