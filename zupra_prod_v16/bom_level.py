from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def create_level_field():
    create_custom_fields({
        "BOM Explosion Item": [{
            "fieldname": "bom_level",
            "label": "Level",
            "fieldtype": "Int",
            "insert_after": "item_code",
            "in_list_view": 1,
            "read_only": 1,
            "columns": 1,
        }]
    })
