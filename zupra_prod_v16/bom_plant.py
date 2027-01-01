import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def create_plant_field():
    create_custom_fields({
        "BOM": [{
            "fieldname": "plant",
            "label": "Plant",
            "fieldtype": "Link",
            "options": "Plant" if frappe.db.exists("DocType", "Plant") else "Branch",
            "insert_after": "company",
            "in_standard_filter": 1,
            "allow_on_submit": 1,
        }]
    })
