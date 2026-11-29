from datetime import date
from urllib.parse import quote
from fastapi import APIRouter, Request, Depends, Form, UploadFile, File
from sqlalchemy.orm import Session
from ..db import get_db
from ..models import Order, Project, Payment, Supplier
from ..common import render, redirect, require_login, get_project, ffloat, fint, safe_next
from ..services import summary
from .. import buying, ordering, storage

router = APIRouter(dependencies=[Depends(require_login)])


def _sup_orders(p: Project, led) -> dict:
    """Per supplier (id as text), the orders a payment to it can be allocated to, with the figures the form shows and checks:
    confirmed first, oldest first, then drafts."""
    out: dict[str, list] = {}
    for ov in ordering.views(p, led):
        if not ov.o.supplier_id:
            continue
        ctx = ordering.pay_context(ov.o, ov)
        out.setdefault(str(ov.o.supplier_id), []).append(dict(
            id=ov.o.id, ref=ov.label, stage=ov.stage, draft=not ov.o.confirmed, number=ov.o.number, total=round(ov.total, 2),
            paid=round(ov.paid, 2), left=round(max(ov.balance, 0.0), 2), dep=round(ov.deposit_left, 2), ctx=ctx,
            pct=ov.o.deposit_pct or 0))
    for rows in out.values():
        rows.sort(key=lambda r: (r["draft"], r["number"]))
    return out


TABS = ("suppliers", "orders", "all")


@router.get("/p/{project_id}/payments")
def payments(request: Request, p: Project = Depends(get_project), db: Session = Depends(get_db), ok: str = "", err: str = "", tab: str = ""):
    """What is paid and what is still owed, in three tabs: one folded card per supplier (the default), to pay order by
    order, and every payment. A payment is recorded on its own page (/payments/new)."""
    tab = tab if tab in TABS else "suppliers"
    s = summary(db, p)
    pays = sorted(p.payments, key=lambda x: (x.paid_on, x.id), reverse=True)
    led = buying.Ledger(p)
    ovs = ordering.views(p, led)
    cards, seen = [], set()  # per supplier: its row of the summary, its orders and its payments
    for r in s["by_sup"]:
        if r["key"]:
            seen.add(r["key"])
            cards.append(dict(r=r, id=r["key"], name=r["label"]))
    for x in pays:  # paid but nothing bought from it on this project yet
        if x.supplier_id and x.supplier_id not in seen and x.supplier is not None:
            seen.add(x.supplier_id)
            cards.append(dict(r=dict(key=x.supplier_id, label=x.supplier.name, bought=0.0, ordered=0.0, credit=0.0, balance=0.0,
                                     paid=sum(y.amount or 0 for y in pays if y.supplier_id == x.supplier_id)), id=x.supplier_id, name=x.supplier.name))
    for c in cards:
        c["ovs"] = [ov for ov in ovs if ov.o.supplier_id == c["id"]]
        c["pays"] = [x for x in pays if x.supplier_id == c["id"]]
        if not c["r"].get("credit"):
            c["r"]["credit"] = round(sum(x.credit for x in c["pays"]), 2)
    return render(request, "payments.html", p=p, s=s, pays=pays, ovs=ovs, cards=cards, tab=tab,
                  refs={ov.o.id: ov.label for ov in ovs}, ORDER_COLORS=ordering.STAGE_COLORS, ok=ok[:300], err=err[:400])


@router.get("/p/{project_id}/payments/new")
def new_payment(request: Request, p: Project = Depends(get_project), db: Session = Depends(get_db), err: str = "", supplier: int = 0):
    """Record a payment: one transfer to a supplier, with its receipt, shared between that supplier's orders."""
    suppliers = db.query(Supplier).order_by(Supplier.name).all()
    led = buying.Ledger(p)
    recent = {}  # per supplier, the payments already recorded [CNY, date]: the form asks before recording one twice
    for x in p.payments:
        recent.setdefault(str(x.supplier_id or 0), []).append([round(x.amount or 0, 2), x.paid_on.isoformat() if x.paid_on else ""])
    return render(request, "payment_new.html", p=p, suppliers=suppliers, today=date.today().isoformat(), err=err[:400],
                  sup_orders=_sup_orders(p, led), recent=recent, chosen=supplier if any(x.id == supplier for x in suppliers) else 0)


def _q(url: str, key: str) -> str:
    return url + ("&" if "?" in url else "?") + key + "="


def _shares(form, currency: str, p: Project) -> tuple[dict[int, float], dict[int, float]]:
    """alloc_<order id> as typed (in the payment's currency) → ({order: CNY}, {order: as typed}), empty and 0 left out."""
    cny, typed = {}, {}
    for k in form.keys():
        if k.startswith("alloc_"):
            oid, v = fint(k[6:]), ffloat(form.get(k), 0)
            if oid and v > 0:
                typed[oid] = v
                cny[oid] = ordering.pay_amount(p, v, currency)
    return cny, typed


@router.post("/p/{project_id}/payments")
async def add_payment(request: Request, p: Project = Depends(get_project), db: Session = Depends(get_db)):
    """A payment recorded on the Payments page: one transfer to a supplier (one receipt), allocated to that supplier's
    orders as typed (alloc_<order id>, in the currency paid); what is not allocated is credit on the supplier's account.
    An order_id alone (older forms) allocates the whole amount to that order. The currency is chosen every time (stored in
    CNY); the checks of the order page (ordering.payment_warnings, per order allocated) and a payment of the same amount
    to the supplier within a week ask first (sure=1)."""
    form = await request.form()
    back = f"/p/{p.id}/payments/new"
    if fint(form.get("supplier_id")):
        back += f"?supplier={fint(form.get('supplier_id'))}"
    order = db.get(Order, fint(form.get("order_id")) or 0)
    if order is not None and order.project_id != p.id:
        order = None
    typed = ffloat(form.get("amount"), 0)
    currency = (form.get("currency") or "").upper()
    if typed <= 0:
        return redirect(_q(back, "err") + quote("Not recorded: type the amount paid."))
    if currency not in ordering.PAY_CURRENCIES:
        return redirect(_q(back, "err") + quote("Not recorded: choose the currency it was paid in, yuan (¥ CNY) or dollars ($ USD)."))
    try:
        paid_on = date.fromisoformat(form.get("paid_on") or "")
    except ValueError:
        paid_on = date.today()
    amount = ordering.pay_amount(p, typed, currency)
    supplier_id = order.supplier_id if order is not None else fint(form.get("supplier_id"))
    if not supplier_id or db.get(Supplier, supplier_id) is None:
        return redirect(_q(back, "err") + quote("Not recorded: choose the supplier you paid."))
    shares, typed_shares = _shares(form, currency, p)
    if order is not None and not shares:
        shares, typed_shares = {order.id: amount}, {order.id: typed}
    if round(sum(shares.values()), 2) > amount + 0.005:
        return redirect(_q(back, "err") + quote(f"Not recorded: the amounts given to orders add up to more than the payment of ¥{amount:,.2f}."))
    led = buying.Ledger(p)
    warns = []
    for x in p.payments:  # the same amount to the same supplier within a week
        if x.supplier_id == supplier_id and abs((x.amount or 0) - amount) <= max(1.0, 0.01 * amount) and x.paid_on and abs((x.paid_on - paid_on).days) <= 7:
            warns.append(f"¥{x.amount:,.2f} was already paid to this supplier on {x.paid_on.isoformat()}: is this the same payment?")
            break
    for oid, cny in shares.items():
        o = db.get(Order, oid)
        if o is None or o.project_id != p.id or o.supplier_id != supplier_id:
            return redirect(_q(back, "err") + quote("Not recorded: allocate only to the chosen supplier's orders."))
        ctx = ordering.pay_context(o, ordering.OrderView(o, led))
        ctx["pays"] = []  # the same payment twice is checked once, for the supplier, above
        warns += ordering.payment_warnings(p, ctx, cny, typed_shares[oid], currency, paid_on)
    if warns and "1" not in form.getlist("sure"):
        return redirect(_q(back, "err") + quote("Not recorded yet: " + " ".join(dict.fromkeys(warns)) + " If it is right, record it again and confirm."))
    kind = form.get("kind") or "Deposit"
    pay = Payment(project_id=p.id, supplier_id=supplier_id, amount=amount, kind=kind, reference=(form.get("reference") or "").strip()[:120],
                  note=(form.get("note") or "").strip()[:255], paid_on=paid_on)
    f = form.get("receipt")
    if f is not None and hasattr(f, "read") and getattr(f, "filename", ""):
        data = await f.read()
        if data:
            pay.receipt_key = storage.save_image(data, f"p{p.id}/receipts")
    db.add(pay)
    db.flush()
    why = ordering.allocate_payment(db, p, pay, shares)
    if why:
        db.rollback()
        return redirect(_q(back, "err") + quote("Not recorded: " + why))
    credit = pay.credit
    refs = ", ".join(ordering.ref(a.order) for a in pay.allocations)
    buying.settle(db, p)  # an order paid in full makes its rooms Paid
    db.commit()
    msg = f"{kind} of ¥{amount:,.2f} (${amount / (p.rate or 1):,.2f}) recorded" + (f" for {refs}" if refs else "")
    msg += f"; ¥{credit:,.2f} stays as credit with the supplier." if credit > 0.005 else "."
    return redirect(f"/p/{p.id}/payments?tab=all&ok=" + quote(msg))


@router.get("/p/{project_id}/payments/{payment_id}/allocate")
def allocate_page(request: Request, payment_id: int, p: Project = Depends(get_project), db: Session = Depends(get_db), err: str = "", next: str = ""):
    """How a payment is shared between its supplier's orders, to change: one box per order (CNY)."""
    pay = db.get(Payment, payment_id)
    if pay is None or pay.project_id != p.id:
        return redirect(f"/p/{p.id}/payments")
    led = buying.Ledger(p)
    rows = _sup_orders(p, led).get(str(pay.supplier_id or 0), [])
    mine = {a.order_id: a.amount for a in pay.allocations}
    for r in rows:
        r["mine"] = round(mine.get(r["id"], 0.0), 2)
        r["left_without"] = round(max(r["total"] - (r["paid"] - r["mine"]), 0.0), 2)  # what the order would still need without this payment
        r["dep_without"] = round(max(r["ctx"]["deposit"] - (r["paid"] - r["mine"]), 0.0), 2)  # its deposit still due without it
    return render(request, "payment_allocate.html", p=p, pay=pay, rows=rows, err=err[:300], next=safe_next(next, f"/p/{p.id}/payments?tab=all"))


@router.post("/p/{project_id}/payments/{payment_id}/allocate")
async def allocate_save(request: Request, payment_id: int, p: Project = Depends(get_project), db: Session = Depends(get_db)):
    pay = db.get(Payment, payment_id)
    if pay is None or pay.project_id != p.id:
        return redirect(f"/p/{p.id}/payments")
    form = await request.form()
    nxt = safe_next(form.get("next") or "", f"/p/{p.id}/payments?tab=all")
    shares, _ = _shares(form, "CNY", p)
    why = ordering.allocate_payment(db, p, pay, shares)
    if why:
        db.rollback()
        return redirect(f"/p/{p.id}/payments/{payment_id}/allocate?err=" + quote(why))
    credit = pay.credit
    buying.settle(db, p)
    db.commit()
    msg = "Payment allocated." + (f" ¥{credit:,.2f} stays as credit with the supplier." if credit > 0.005 else "")
    sep = "&" if "?" in nxt.split("#")[0] else "?"
    base, _, anchor = nxt.partition("#")
    return redirect(base + sep + "ok=" + quote(msg) + ("#" + anchor if anchor else ""))


@router.post("/p/{project_id}/payments/{payment_id}/delete")
def delete_payment(payment_id: int, p: Project = Depends(get_project), db: Session = Depends(get_db), next: str = Form("")):
    pay = db.get(Payment, payment_id)
    if pay and pay.project_id == p.id:
        if pay.receipt_key:
            storage.delete_image(pay.receipt_key)
        db.delete(pay)
        buying.settle(db, p)  # an order no longer paid in full: its rooms go back to Ordered
        db.commit()
    return redirect(safe_next(next, f"/p/{p.id}/payments?tab=all"))
