"""Actions the Ask Zupra chatbot can perform.

To add a new action: write a function and put @action(...) above it.
- Read-only actions run immediately.
- Actions with confirm=True need a prepare() function (it checks the data
  and builds the summary) and wait for the user to say "yes".
Every action runs as the logged-in user, so normal ERPNext permissions apply.
"""
import frappe
from frappe.utils import flt, getdate, nowdate

ACTIONS = {}


def action(name, description, properties, required, confirm=False, prepare=None):
    def wrap(fn):
        ACTIONS[name] = {
            "fn": fn,
            "confirm": confirm,
            "prepare": prepare,
            "declaration": {
                "name": name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }
        return fn

    return wrap


def tool_declarations():
    return [a["declaration"] for a in ACTIONS.values()]


# ---------------------------------------------------------------- read-only

@action(
    "search_customer",
    "Find customers by part of their name. Use this to get the exact customer ID "
    "before creating a sales order.",
    {"query": {"type": "string", "description": "Part of the customer name"}},
    ["query"],
)
def search_customer(query):
    q = f"%{query}%"
    rows = frappe.get_list(
        "Customer",
        filters={"disabled": 0},
        or_filters=[["customer_name", "like", q], ["name", "like", q]],
        fields=["name", "customer_name", "customer_group"],
        limit_page_length=5,
    )
    return {"matches": rows}


@action(
    "search_item",
    "Find items by part of their code or name. Use this to get the exact item code "
    "before creating a sales order.",
    {"query": {"type": "string", "description": "Part of the item code or name"}},
    ["query"],
)
def search_item(query):
    q = f"%{query}%"
    rows = frappe.get_list(
        "Item",
        filters={"disabled": 0, "is_sales_item": 1},
        or_filters=[["item_code", "like", q], ["item_name", "like", q]],
        fields=["item_code", "item_name", "stock_uom"],
        limit_page_length=5,
    )
    return {"matches": rows}


@action(
    "check_stock",
    "Check available stock of an item in each warehouse.",
    {"item_code": {"type": "string", "description": "Exact item code"}},
    ["item_code"],
)
def check_stock(item_code):
    if not frappe.db.exists("Item", item_code):
        frappe.throw(f"Item '{item_code}' not found. Use search_item to find the exact code.")
    rows = frappe.get_list(
        "Bin",
        filters={"item_code": item_code},
        fields=["warehouse", "actual_qty", "reserved_qty", "projected_qty"],
        limit_page_length=50,
    )
    return {
        "item_code": item_code,
        "total_actual_qty": sum(flt(r.actual_qty) for r in rows),
        "by_warehouse": rows,
    }


# ------------------------------------------------------------ create sales order

def _prepare_sales_order(args):
    """Check everything BEFORE asking the user to confirm."""
    frappe.has_permission("Sales Order", "create", throw=True)

    customer = args.get("customer")
    if not customer or not frappe.db.exists("Customer", customer):
        frappe.throw(f"Customer '{customer}' not found. Use search_customer to find the exact customer ID.")

    items = args.get("items") or []
    if not items:
        frappe.throw("At least one item is required.")

    clean_items = []
    for it in items:
        code = it.get("item_code")
        qty = flt(it.get("qty"))
        if not code or not frappe.db.exists("Item", code):
            frappe.throw(f"Item '{code}' not found. Use search_item to find the exact item code.")
        if qty <= 0:
            frappe.throw(f"Quantity for {code} must be more than 0.")
        row = {"item_code": code, "qty": qty}
        if it.get("rate") is not None:
            row["rate"] = flt(it.get("rate"))
        clean_items.append(row)

    if not args.get("delivery_date"):
        frappe.throw("Delivery date is required.")
    delivery_date = getdate(args["delivery_date"])
    if delivery_date < getdate(nowdate()):
        frappe.throw("Delivery date cannot be in the past.")

    clean = {
        "customer": customer,
        "items": clean_items,
        "delivery_date": str(delivery_date),
    }
    lines = "\n".join(
        f"  - {r['item_code']} x {r['qty']:g}" + (f" @ {r['rate']:g}" if "rate" in r else "")
        for r in clean_items
    )
    summary = (
        "Please confirm this **Sales Order** (it will be saved as a **Draft**):\n\n"
        f"- **Customer:** {customer}\n"
        f"- **Delivery date:** {delivery_date}\n"
        f"- **Items:**\n{lines}\n"
        "- Prices not given above will come from the price list."
    )
    return clean, summary


@action(
    "create_sales_order",
    "Create a new Sales Order (saved as Draft). Only call this when you have the exact "
    "customer ID, exact item codes with quantities, and the delivery date. "
    "The user is asked to confirm before it is really created.",
    {
        "customer": {"type": "string", "description": "Exact customer ID from search_customer"},
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "item_code": {"type": "string", "description": "Exact item code from search_item"},
                    "qty": {"type": "number"},
                    "rate": {"type": "number", "description": "Only if the user gave a price"},
                },
                "required": ["item_code", "qty"],
            },
        },
        "delivery_date": {"type": "string", "description": "YYYY-MM-DD"},
    },
    ["customer", "items", "delivery_date"],
    confirm=True,
    prepare=_prepare_sales_order,
)
def create_sales_order(customer, items, delivery_date):
    company = frappe.defaults.get_user_default("Company") or frappe.db.get_single_value(
        "Global Defaults", "default_company"
    )
    doc = frappe.get_doc(
        {
            "doctype": "Sales Order",
            "customer": customer,
            "company": company,
            "transaction_date": nowdate(),
            "delivery_date": delivery_date,
            "items": [dict(row, delivery_date=delivery_date) for row in items],
        }
    )
    doc.run_method("set_missing_values")
    doc.run_method("calculate_taxes_and_totals")
    doc.insert()  # permission checks apply (not ignored)
    doc.add_comment("Comment", "Created by the Ask Zupra chatbot")
    return {
        "message": (
            f"Sales Order [{doc.name}](/app/sales-order/{doc.name}) was created as a **Draft**. "
            f"Total: {doc.get_formatted('grand_total')}. Please review it and submit when ready."
        )
    }


# ====================================================================
# GENERIC ACTIONS: work for ANY module (Customer, Supplier, Item, Lead,
# Purchase Order, Leave Application, ...). Frappe permissions still apply.
# Optional site_config keys:
#   ask_zupra_allowed_doctypes  = ["Customer", "Supplier", ...]  (only these)
#   ask_zupra_blocked_doctypes  = ["Journal Entry", ...]          (extra blocks)
# ====================================================================
import json
from urllib.parse import quote

BLOCKED_DOCTYPES = {
    "User", "Role", "Has Role", "DocPerm", "Custom DocPerm", "User Permission",
    "DocType", "Custom Field", "Property Setter", "Server Script", "Client Script",
    "System Settings", "Error Log", "Access Log", "Activity Log", "Version",
    "Deleted Document", "Email Account", "Email Domain", "Notification", "Webhook",
    "Workflow", "Workflow State", "Report", "Print Format", "Data Import",
    "Scheduled Job Type", "Patch Log", "OAuth Client", "OAuth Bearer Token",
    "API Request Log", "Integration Request", "Session Default Settings",
}
FORBIDDEN_KEYS = {
    "name", "owner", "creation", "modified", "modified_by", "docstatus", "doctype",
    "idx", "parent", "parenttype", "parentfield", "amended_from",
}
SKIP_FIELD_TYPES = {
    "Section Break", "Column Break", "Tab Break", "HTML", "Button", "Heading", "Fold",
    "Image", "Attach", "Attach Image", "Signature", "Geolocation", "Barcode", "Code",
    "Text Editor", "HTML Editor", "Markdown Editor", "Password", "Read Only",
    "Table MultiSelect", "JSON",
}


def _check_doctype(doctype):
    if not doctype or not frappe.db.exists("DocType", doctype):
        frappe.throw(
            f"DocType '{doctype}' does not exist. Use the exact name, for example 'Customer' or 'Purchase Order'."
        )
    allowed = frappe.conf.get("ask_zupra_allowed_doctypes")
    blocked = BLOCKED_DOCTYPES | set(frappe.conf.get("ask_zupra_blocked_doctypes") or [])
    if doctype in blocked or (allowed and doctype not in allowed):
        frappe.throw(f"The chatbot is not allowed to work with '{doctype}'.")
    meta = frappe.get_meta(doctype)
    if meta.issingle or meta.istable or getattr(meta, "is_virtual", 0):
        frappe.throw(f"'{doctype}' is not a normal document type, so the chatbot cannot use it.")
    return meta


def _parse_json(text):
    try:
        data = json.loads(text) if isinstance(text, str) else text
    except ValueError:
        frappe.throw("The values are not valid JSON.")
    if not isinstance(data, dict):
        frappe.throw("Expected a JSON object like {\"field\": \"value\"}.")
    return data


def _field_info(meta, limit):
    out = []
    for f in meta.fields:
        if f.fieldtype in SKIP_FIELD_TYPES or f.hidden or f.read_only:
            continue
        item = {
            "fieldname": f.fieldname,
            "label": f.label,
            "type": f.fieldtype,
            "required": bool(f.reqd),
            "has_default": bool(f.default),
        }
        if f.fieldtype == "Select":
            item["options"] = [o for o in (f.options or "").split("\n") if o]
        elif f.fieldtype in ("Link", "Table"):
            item["options"] = f.options
        out.append(item)
    out.sort(key=lambda x: not x["required"])
    return out[:limit]


def _clean_values(meta, values, label):
    """Check field names, links and select options. Child tables are checked row by row."""
    clean = {}
    for key, value in values.items():
        if key in FORBIDDEN_KEYS:
            continue
        field = meta.get_field(key)
        if not field:
            frappe.throw(f"'{key}' is not a field of {label}. Use get_doctype_info to see the valid field names.")
        if field.fieldtype == "Table":
            if not isinstance(value, list) or not all(isinstance(r, dict) for r in value):
                frappe.throw(f"'{key}' must be a list of rows.")
            child = frappe.get_meta(field.options)
            clean[key] = [_clean_values(child, r, f"{label} > {key}") for r in value]
            continue
        if isinstance(value, (dict, list)):
            frappe.throw(f"'{key}' must be a simple value.")
        if field.fieldtype == "Link" and value not in (None, ""):
            if not frappe.db.exists(field.options, value):
                frappe.throw(
                    f"{field.options} '{value}' not found (field '{key}'). Use search_records to find the exact ID."
                )
        if field.fieldtype == "Select" and value not in (None, ""):
            opts = [o for o in (field.options or "").split("\n") if o]
            if opts and str(value) not in opts:
                frappe.throw(f"'{value}' is not valid for '{key}'. Allowed: {', '.join(opts)}")
        clean[key] = value
    return clean


def _describe(clean):
    lines = []
    for k, v in clean.items():
        if isinstance(v, list):
            lines.append(f"- **{k}:**")
            for i, row in enumerate(v, 1):
                lines.append(f"  - row {i}: " + ", ".join(f"{a} = {b}" for a, b in row.items()))
        else:
            lines.append(f"- **{k}:** {v}")
    return "\n".join(lines)


@action(
    "get_doctype_info",
    "Show the fields of ANY document type: exact field names, which are required, and valid options. "
    "Call this BEFORE create_record so you use the exact field names and ask the user for required details.",
    {"doctype": {"type": "string", "description": "Exact DocType name, e.g. Supplier or Purchase Order"}},
    ["doctype"],
)
def get_doctype_info(doctype):
    meta = _check_doctype(doctype)
    frappe.has_permission(doctype, "create", throw=True)
    fields = _field_info(meta, 60)
    for f in fields:
        if f["type"] == "Table":
            f["child_fields"] = _field_info(frappe.get_meta(f["options"]), 30)
    return {"doctype": doctype, "fields": fields}


@action(
    "search_records",
    "Find records of ANY document type by part of the name or ID (customer, supplier, item, employee, "
    "warehouse, lead...). Use it to get the exact ID of every linked record before create_record.",
    {
        "doctype": {"type": "string", "description": "Exact DocType name, e.g. Supplier"},
        "query": {"type": "string", "description": "Part of the name or ID"},
    },
    ["doctype", "query"],
)
def search_records(doctype, query):
    meta = _check_doctype(doctype)
    frappe.has_permission(doctype, "read", throw=True)
    valid = set(meta.get_valid_columns())
    cols = ["name"]
    for f in [meta.title_field] + list(meta.get_search_fields() or []):
        if f and f in valid and f not in cols:
            cols.append(f)
    q = f"%{query}%"
    filters = {"disabled": 0} if "disabled" in valid else {}
    rows = frappe.get_list(
        doctype,
        filters=filters,
        or_filters=[[c, "like", q] for c in cols],
        fields=cols[:5],
        limit_page_length=5,
    )
    return {"matches": rows}


@action(
    "list_records",
    "List recent records of ANY document type, optionally filtered by simple equal conditions, "
    "for example open leave applications or draft purchase orders.",
    {
        "doctype": {"type": "string", "description": "Exact DocType name"},
        "filters_json": {"type": "string", "description": "Optional JSON object of equal filters, using exact fieldnames"},
        "fields": {"type": "array", "items": {"type": "string"}, "description": "Optional fieldnames to show"},
        "limit": {"type": "integer", "description": "How many records, max 20"},
    },
    ["doctype"],
)
def list_records(doctype, filters_json=None, fields=None, limit=10):
    meta = _check_doctype(doctype)
    frappe.has_permission(doctype, "read", throw=True)
    valid = set(meta.get_valid_columns())
    filters = _parse_json(filters_json) if filters_json else {}
    for k, v in filters.items():
        if k not in valid:
            frappe.throw(f"'{k}' is not a field of {doctype}.")
        if isinstance(v, (dict, list)):
            frappe.throw("Only simple equal filters are supported.")
    cols = []
    for c in fields or []:
        f = meta.get_field(c)
        if c in valid and not (f and f.fieldtype == "Password") and c not in cols:
            cols.append(c)
    if "name" not in cols:
        cols.insert(0, "name")
    rows = frappe.get_list(
        doctype,
        filters=filters,
        fields=cols[:8],
        order_by="modified desc",
        limit_page_length=min(int(limit or 10), 20),
    )
    return {"records": rows}


def _prepare_record(args):
    """Check everything BEFORE asking the user to confirm."""
    doctype = args.get("doctype")
    meta = _check_doctype(doctype)
    frappe.has_permission(doctype, "create", throw=True)
    values = _parse_json(args.get("values_json"))
    clean = _clean_values(meta, values, doctype)
    if not clean:
        frappe.throw("No field values were given.")
    summary = f"Please confirm: create a new **{doctype}**\n\n" + _describe(clean)
    return {"doctype": doctype, "values": clean}, summary


@action(
    "create_record",
    "Create a new document of ANY type (Customer, Supplier, Item, Lead, Purchase Order, Leave Application...). "
    "First call get_doctype_info for the exact field names, and search_records for the exact ID of each "
    "linked record. The user is asked to confirm before it is created.",
    {
        "doctype": {"type": "string", "description": "Exact DocType name, e.g. Supplier"},
        "values_json": {
            "type": "string",
            "description": "JSON object of field values using exact fieldnames. "
            "Child tables are lists of row objects.",
        },
    },
    ["doctype", "values_json"],
    confirm=True,
    prepare=_prepare_record,
)
def create_record(doctype, values):
    doc = frappe.get_doc(dict(values, doctype=doctype))
    if hasattr(doc, "set_missing_values"):
        doc.run_method("set_missing_values")
    doc.insert()  # permission checks apply (not ignored). Never submits.
    doc.add_comment("Comment", "Created by the Ask Zupra chatbot")
    state = " as a **Draft**" if frappe.get_meta(doctype).is_submittable else ""
    url = f"/app/{frappe.scrub(doctype).replace('_', '-')}/{quote(doc.name)}"
    return {"message": f"{doctype} [{doc.name}]({url}) was created{state}."}
