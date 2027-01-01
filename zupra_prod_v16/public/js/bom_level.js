frappe.ui.form.on("BOM", {
    async refresh(frm) {
        if (frm.is_new()) return;
        const name = frm.doc.name;
        const levels = {};
        const cache = {};

        async function walk(items, level) {
            for (const row of items || []) {
                if (row.bom_no && !row.do_not_explode) {
                    cache[row.bom_no] ||= frappe.db.get_doc("BOM", row.bom_no);
                    await walk((await cache[row.bom_no]).items, level + 1);
                } else {
                    levels[row.item_code] = Math.max(levels[row.item_code] || 0, level);
                }
            }
        }

        await walk(frm.doc.items, 1);
        if (frm.doc.name !== name) return;

        (frm.doc.exploded_items || []).forEach((row) => {
            row.bom_level = levels[row.item_code];
        });
        frm.refresh_field("exploded_items");
    },
});
