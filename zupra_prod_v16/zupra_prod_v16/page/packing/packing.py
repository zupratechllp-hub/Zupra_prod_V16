import frappe
from frappe import _
from frappe.utils import flt, now_datetime


def _check(bom_no, qty, source, wip, fg):
    if not bom_no:
        frappe.throw(_("Select a BOM first"))
    if flt(qty) <= 0:
        frappe.throw(_("Quantity must be greater than zero"))
    for label, value in (
        (_("Source warehouse"), source),
        (_("Work-in-progress warehouse"), wip),
        (_("Target warehouse"), fg),
    ):
        if not value:
            frappe.throw(_("{0} is required").format(label))


def _work_order(bom_no, qty, source, wip, fg, work_order=None):
    bom = frappe.get_doc("BOM", bom_no)
    if bom.docstatus != 1 or not bom.is_active:
        frappe.throw(_("BOM {0} must be submitted and active").format(bom_no))
    if work_order and frappe.db.get_value("Work Order", work_order, "bom_no") != bom_no:
        work_order = None
    if work_order:
        wo = frappe.get_doc("Work Order", work_order)
        if wo.docstatus != 0:
            frappe.throw(_("Work Order {0} is already submitted").format(work_order))
    else:
        wo = frappe.new_doc("Work Order")
        wo.planned_start_date = now_datetime()
    wo.company = bom.company
    wo.production_item = bom.item
    wo.bom_no = bom.name
    wo.qty = flt(qty)
    wo.source_warehouse = source
    wo.wip_warehouse = wip
    wo.fg_warehouse = fg
    wo.save()
    return wo, bom


def _entry(work_order, purpose, qty):
    from erpnext.manufacturing.doctype.work_order.work_order import make_stock_entry

    entry = frappe.get_doc(make_stock_entry(work_order, purpose, qty))
    entry.insert()
    entry.submit()
    return entry.name


def _default_wh(fieldnames, name_like):
    company = frappe.defaults.get_user_default("Company")
    meta = frappe.get_meta("Manufacturing Settings")
    for f in fieldnames:
        if meta.has_field(f):
            v = frappe.db.get_single_value("Manufacturing Settings", f)
            if v:
                return v
    filters = {"is_group": 0, "name": ["like", name_like]}
    if company:
        filters["company"] = company
    return frappe.db.get_value("Warehouse", filters, "name")


@frappe.whitelist()
def get_defaults():
    return {
        "wip_warehouse": _default_wh(["default_wip_warehouse"], "Work In Progress%"),
        "fg_warehouse": _default_wh(["default_fg_warehouse"], "Finished Goods%"),
    }


@frappe.whitelist()
def save_draft(bom_no, qty, source_warehouse, wip_warehouse, fg_warehouse, work_order=None):
    _check(bom_no, qty, source_warehouse, wip_warehouse, fg_warehouse)
    wo, bom = _work_order(bom_no, qty, source_warehouse, wip_warehouse, fg_warehouse, work_order)
    return {"work_order": wo.name, "status": "Draft"}


def _finish_job_cards(wo):
    from frappe.utils import add_to_date

    def cards():
        return frappe.get_all(
            "Job Card",
            filters={"work_order": wo.name, "docstatus": 0},
            pluck="name",
            order_by="creation asc",
        )

    names = cards()
    if not names and not frappe.db.exists("Job Card", {"work_order": wo.name}):
        from erpnext.manufacturing.doctype.work_order import work_order as wo_mod
        for row in wo.get("operations") or []:
            wo_mod.create_job_card(wo, row, auto_create=True)
        names = cards()
    start = add_to_date(now_datetime(), minutes=-10 * (len(names) + 1))
    for name in names:
        jc = frappe.get_doc("Job Card", name)
        if not jc.get("time_logs"):
            jc.append("time_logs", {
                "from_time": start,
                "to_time": add_to_date(start, minutes=5),
                "time_in_mins": 5,
                "completed_qty": flt(jc.for_quantity),
            })
        jc.total_completed_qty = flt(jc.for_quantity)
        jc.save()
        jc.submit()
        start = add_to_date(start, minutes=10)
    return names


@frappe.whitelist()
def complete_run(bom_no, qty, source_warehouse, wip_warehouse, fg_warehouse, work_order=None):
    _check(bom_no, qty, source_warehouse, wip_warehouse, fg_warehouse)
    if work_order and frappe.db.get_value("Work Order", work_order, "docstatus") == 1:
        wo = frappe.get_doc("Work Order", work_order)
        bom = frappe.get_doc("BOM", wo.bom_no)
        if wo.status == "Completed":
            frappe.throw(_("Work Order {0} is already completed").format(work_order))
    else:
        wo, bom = _work_order(bom_no, qty, source_warehouse, wip_warehouse, fg_warehouse, work_order)
        wo.submit()
    transfer = frappe.db.exists(
        "Stock Entry",
        {"work_order": wo.name, "purpose": "Material Transfer for Manufacture", "docstatus": 1},
    )
    if not transfer:
        transfer = _entry(wo.name, "Material Transfer for Manufacture", wo.qty)
    wo.reload()
    job_cards = []
    if wo.get("operations"):
        job_cards = _finish_job_cards(wo)
        wo.reload()
    manufacture = _entry(wo.name, "Manufacture", wo.qty)
    wo.reload()
    return {
        "work_order": wo.name,
        "transfer": transfer,
        "job_cards": job_cards,
        "manufacture": manufacture,
        "status": wo.status,
        "completed": wo.status == "Completed",
    }


@frappe.whitelist()
def get_run_result(work_order):
    wo = frappe.get_doc("Work Order", work_order)
    entries = frappe.get_all(
        "Stock Entry",
        filters={"work_order": work_order, "docstatus": 1},
        fields=["name", "purpose", "process_loss_qty"],
        order_by="creation asc",
    )
    transfer = next((e.name for e in entries if e.purpose == "Material Transfer for Manufacture"), None)
    manufacture = next((e.name for e in entries if e.purpose == "Manufacture"), None)
    loss = sum(flt(e.process_loss_qty) for e in entries if e.purpose == "Manufacture")
    planned = flt(wo.qty)
    produced = flt(wo.produced_qty)
    materials = []
    if transfer:
        materials = frappe.get_all(
            "Stock Entry Detail",
            filters={"parent": transfer},
            fields=["item_code", "item_name", "qty", "uom"],
        )
    return {
        "work_order": wo.name,
        "item_name": wo.item_name,
        "status": wo.status,
        "planned_qty": planned,
        "produced_qty": produced,
        "loss_qty": loss,
        "yield_pct": round(produced / planned * 100, 1) if planned else 0,
        "transfer": transfer,
        "manufacture": manufacture,
        "materials": materials,
    }
