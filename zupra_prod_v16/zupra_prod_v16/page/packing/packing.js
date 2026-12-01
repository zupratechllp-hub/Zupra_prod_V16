frappe.pages["packing"].on_page_load = function (wrapper) {
  const page = frappe.ui.make_app_page({
    parent: wrapper,
    title: __("Packing"),
    single_column: true,
  });

  const CHK =
    '<svg class="pk-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.8 2.8L16 9.8"/></svg>';
  const WARN =
    '<svg class="pk-ic pk-ic-warn" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 2.5 20h19L12 3z"/><path d="M12 10v4M12 17.5h.01"/></svg>';

  const state = { bom: null, stock: null };

  function esc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function num(v, d) {
    return Number(v || 0).toLocaleString(undefined, { maximumFractionDigits: d == null ? 3 : d });
  }
  function field(label, value) {
    return '<div class="pk-field"><label>' + label + '</label><input type="text" value="' + esc(value) + '"></div>';
  }
  function compRow(label, value) {
    return '<div class="pk-comp"><span>' + CHK + label + "</span><b>" + value + "</b></div>";
  }
  function barcode() {
    let x = 0, bars = "";
    for (let i = 0; i < 46; i++) {
      const w = ((i * 7 + 3) % 4) + 1;
      if (i % 2 === 0) bars += '<rect x="' + x + '" y="0" width="' + w + '" height="70"/>';
      x += w;
    }
    return '<svg viewBox="0 0 ' + x + ' 70" preserveAspectRatio="none" role="img" aria-label="Barcode">' + bars + "</svg>";
  }

  const html =
    '<div class="pk">' +
    '<div class="pk-top"><div>' +
      '<div class="pk-crumb">Packing / Packing Run / New</div>' +
      '<div class="pk-h1">New Packing Run <span class="pk-badge">Draft</span></div>' +
    '</div><div class="pk-actions">' +
      '<button type="button" class="pk-btn" data-pk="save">Save draft</button>' +
      '<button type="button" class="pk-btn pk-btn-primary" data-pk="complete">Complete run and print labels</button>' +
    '</div></div>' +
    '<div class="pk-grid">' +
    '<div class="pk-col">' +
      '<div class="pk-card"><div class="pk-head"><div class="pk-title">Source and customer</div></div>' +
        '<div class="pk-seg"><button type="button" class="on">Own brand</button><button type="button">Contract packing</button></div>' +
        '<div class="pk-row c2">' +
          '<div data-pk="bom"></div>' +
          field("Customer order", "SO-0042 · City Distributors") +
        "</div>" +
        '<div class="pk-ok-line" data-pk="bom-info" style="display:none"></div>' +
      "</div>" +
      '<div class="pk-card"><div class="pk-head"><div class="pk-title">Pack and quantity</div></div>' +
        '<div class="pk-row c3">' +
          field("Pack size", "5 g sachet") +
          '<div class="pk-field"><label data-pk="qty-label">Quantity</label><input type="number" min="0" step="any" data-pk="qty" placeholder="Select a BOM first"></div>' +
          field("Boxes", "400 boxes of 50") +
        "</div>" +
        '<div class="pk-row c3">' +
          field("Packing line", "Sachet Packing Machine 1") + field("Shift", "Shift A") + field("Operator", "R. Patil") +
        "</div>" +
      "</div>" +
      '<div class="pk-card"><div class="pk-head"><div class="pk-title">Materials needed</div><span class="pk-note" data-pk="bom-note">Select a BOM</span></div>' +
        '<table class="pk-table"><thead><tr><th>Item</th><th>Warehouse</th><th>Required qty</th><th>Stock</th></tr></thead>' +
        '<tbody data-pk="mat-body"></tbody></table>' +
        '<div class="pk-cost" data-pk="cost"></div>' +
      "</div>" +
    "</div>" +
    '<div class="pk-col">' +
      '<div class="pk-card"><div class="pk-head"><div class="pk-title">Mass balance</div><span class="pk-note">Updates from the line counter</span></div>' +
        '<div class="pk-yield"><b>97.5%</b><span>yield on this run</span></div>' +
        '<div class="pk-bar"><i></i><em></em></div>' +
        '<div class="pk-stats">' +
          "<div><b>102.0 kg</b><span>Coffee issued</span></div>" +
          "<div><b>99.5 kg</b><span>Packed (19,900 sachets)</span></div>" +
          "<div><b>2.5 kg</b><span>Loss (2.45%)</span></div>" +
        "</div>" +
        '<div class="pk-warn"><b>Loss is above the 2.0% allowance</b>Ask Zupra: check film seal and filler weight before the next run.</div>' +
      "</div>" +
      '<div class="pk-card"><div class="pk-head"><div class="pk-title">Compliance</div></div>' +
        compRow("FSSAI licence", "11224999000123") +
        compRow("Declared net quantity", "5 g per sachet") +
        compRow("Check-weigh sample", "30 of 30 within limit") +
        compRow("Best-before date", "365 days from packing") +
      "</div>" +
      '<div class="pk-card"><div class="pk-head"><div class="pk-title">Carton label preview</div><button type="button" class="pk-btn-line" data-pk="print">Print 400 labels</button></div>' +
        '<div class="pk-label-wrap">' +
          '<div class="pk-label"><strong>Sample Coffee Packers</strong>Instant coffee powder · 5 g x 50 sachets<br>' +
            "<b>Batch BN-FG-2611-01</b><br>Mfd 27 Nov 2026 Best before 27 Nov 2027<br>FSSAI Lic. 11224999000123<br>MRP Rs 250 (incl. all taxes)</div>" +
          '<div class="pk-bars">' + barcode() + "8 901234 560017</div>" +
        "</div>" +
      "</div>" +
    "</div></div>" +
    '<div class="pk-foot">Sample data for demonstration</div></div>';

  const $m = $(page.main);
  $m.html(html);

  const $qty = $m.find("[data-pk='qty']");
  const $body = $m.find("[data-pk='mat-body']");

  // BOM No: same Link field as on the Work Order
  const bomControl = frappe.ui.form.make_control({
    parent: $m.find("[data-pk='bom']"),
    df: {
      fieldtype: "Link",
      fieldname: "bom_no",
      options: "BOM",
      label: __("BOM No"),
      placeholder: __("Select BOM"),
      get_query: function () {
        return { filters: { docstatus: 1, is_active: 1 } };
      },
      change: function () {
        load_bom(bomControl.get_value());
      },
    },
    render_input: true,
  });

  function empty(msg) {
    $body.html('<tr><td colspan="4" class="pk-empty">' + esc(msg) + "</td></tr>");
  }
  empty("Select a BOM to load its required items.");

  function reset() {
    state.bom = null;
    state.stock = null;
    $qty.val("");
    $m.find("[data-pk='qty-label']").text("Quantity");
    $m.find("[data-pk='bom-info']").hide();
    $m.find("[data-pk='bom-note']").text("Select a BOM");
    $m.find("[data-pk='cost']").text("");
    empty("Select a BOM to load its required items.");
  }

  function load_bom(name) {
    if (!name) return reset();
    frappe.call({
      method: "frappe.client.get",
      args: { doctype: "BOM", name: name },
      freeze: true,
      callback: function (r) {
        const bom = r.message;
        if (!bom) return reset();
        state.bom = bom;
        state.stock = null;
        $qty.val(bom.quantity);
        $m.find("[data-pk='qty-label']").text("Quantity (" + (bom.uom || "") + ")");
        $m.find("[data-pk='bom-note']").text("From BOM " + bom.name);
        $m.find("[data-pk='bom-info']")
          .html(CHK + esc((bom.item_name || bom.item) + " · makes " + num(bom.quantity) + " " + (bom.uom || "") + " · " + (bom.items || []).length + " required items"))
          .show();
        render();
        fetch_stock(bom);
      },
    });
  }

  function fetch_stock(bom) {
    const codes = Array.from(new Set((bom.items || []).map(function (i) { return i.item_code; })));
    if (!codes.length) return;
    frappe.call({
      method: "frappe.client.get_list",
      args: {
        doctype: "Bin",
        fields: ["item_code", "warehouse", "actual_qty"],
        filters: { item_code: ["in", codes] },
        limit_page_length: 1000,
      },
      callback: function (r) {
        const map = {};
        (r.message || []).forEach(function (b) {
          const e = (map[b.item_code] = map[b.item_code] || { total: 0, wh: {} });
          e.total += b.actual_qty || 0;
          e.wh[b.warehouse] = (e.wh[b.warehouse] || 0) + (b.actual_qty || 0);
        });
        state.stock = map;
        render();
      },
      error: function () {
        state.stock = null;
        render();
      },
    });
  }

  function render() {
    const bom = state.bom;
    if (!bom) return;
    const qty = parseFloat($qty.val()) || 0;
    const base = parseFloat(bom.quantity) || 1;
    const scale = qty / base;
    const items = bom.items || [];
    if (!items.length) return empty("This BOM has no items.");

    $body.html(
      items.map(function (i) {
        const req = (i.qty || 0) * scale;
        let stockCell = "—";
        let cls = "";
        if (state.stock) {
          const e = state.stock[i.item_code] || { total: 0, wh: {} };
          const avail = i.source_warehouse ? e.wh[i.source_warehouse] || 0 : e.total;
          if (avail + 1e-9 >= req) {
            stockCell = CHK + "OK";
            cls = "stock";
          } else {
            stockCell = WARN + "Short by " + num(req - avail);
            cls = "stock short";
          }
        }
        return (
          "<tr><td>" + esc(i.item_name || i.item_code) + '<div class="pk-sub">' + esc(i.item_code) + "</div></td>" +
          "<td>" + esc(i.source_warehouse || "—") + "</td>" +
          '<td class="num">' + num(req) + " " + esc(i.uom || "") + "</td>" +
          '<td class="' + cls + '">' + stockCell + "</td></tr>"
        );
      }).join("")
    );

    const cost = ((parseFloat(bom.total_cost) || 0) / base) * qty;
    let costText;
    try {
      costText = format_currency(cost, bom.currency);
    } catch (e) {
      costText = cost.toFixed(2);
    }
    $m.find("[data-pk='cost']").text("Estimated cost for " + num(qty) + " " + (bom.uom || "") + ": " + costText);
  }

  $qty.on("input", render);

  $m.on("click", ".pk-seg button", function () {
    $(this).addClass("on").siblings().removeClass("on");
  });
  $m.on("click", "[data-pk='save']", function () {
    frappe.show_alert({ message: __("Draft saved"), indicator: "green" });
  });
  $m.on("click", "[data-pk='complete']", function () {
    frappe.show_alert({ message: __("Run completed. Printing 400 labels"), indicator: "green" });
  });
  $m.on("click", "[data-pk='print']", function () {
    frappe.show_alert({ message: __("Printing 400 labels"), indicator: "green" });
  });
};
