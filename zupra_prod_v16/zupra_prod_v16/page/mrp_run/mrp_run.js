frappe.pages["mrp-run"].on_page_load = function (wrapper) {
  const page = frappe.ui.make_app_page({
    parent: wrapper,
    title: __("MRP Run"),
    single_column: true,
  });

  const KEY = "zu_mrp_variants";
  const MULTI =
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h12M3 12h8M3 18h8M17 14v8M13 18h8"/></svg>';
  const PLAY =
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 4l14 8-14 8z"/></svg>';
  const GROUPS = [
    ["wh", "Plant", "Warehouse", "Link", "Warehouse"],
    ["item", "Material", "Item", "Link", "Item"],
    ["grp", "Product Group", "Item Group", "Link", "Item Group"],
    ["ctl", "MRP Controller", "MRP Controller", "Text", ""],
  ];
  const SCOPES = ["A - All Materials", "B - Finished Goods", "C - Raw Materials", "D - Semi-finished Goods"];
  const SCHEDULING = ["Basic dates", "Lead time scheduling"];
  const MODES = ["Net change planning", "Regenerative planning", "Net change in planning horizon"];
  const CHECKS = [
    ["bom", "Changed BOM Components", "Plan components of BOMs changed since the last run"],
    ["order", "All Order BOM Components", "Plan every component used in open orders"],
    ["xfer", "Stock Transfer Materials", "Include materials supplied from another warehouse"],
  ];
  const CHECKS2 = [
    ["regen", "Regenerative Planning", "Plan all materials, not only those with changes"],
    ["joblog", "Output Material List (Job Log)", "Write every planned material to the job log"],
  ];

  function opts(list, placeholder) {
    return '<option value="">' + placeholder + "</option>" + list.map(function (o) { return "<option>" + o + "</option>"; }).join("");
  }
  function select(key, list, placeholder) {
    return '<select data-mr-in="' + key + '">' + opts(list, placeholder) + "</select>";
  }
  function check(c) {
    return '<label class="mr-check"><input type="checkbox" data-mr-check="' + c[0] + '"><span><b>' + c[1] + "</b><i>" + c[2] + "</i></span></label>";
  }
  function side(g, end) {
    const label = g[2] + (end === "to" ? " (to)" : "");
    if (g[3] === "Link") return '<div data-mr="' + g[0] + "-" + end + '"></div>';
    return '<input type="text" data-mr-in="' + g[0] + "-" + end + '" placeholder="' + label + '">';
  }
  const groups = GROUPS.map(function (g) {
    return '<div class="mr-group"><div class="mr-lab">' + g[1] + '</div><div class="mr-pair">' +
      side(g, "from") + '<span class="mr-to">to</span>' + side(g, "to") +
      '<button type="button" class="mr-multi" data-mr-multi="' + g[0] + '" title="Multiple selection">' + MULTI + "</button></div></div>";
  }).join("");

  const html =
    '<div class="mr">' +
    '<div class="mr-top"><div><div class="mr-crumb">MRP / MRP Run</div>' +
      '<div class="mr-h1">MRP Run <span class="mr-badge" data-mr="status">Not Run</span></div></div>' +
      '<div class="mr-actions"><select class="mr-variant" data-mr-in="variant"></select>' +
      '<button type="button" class="mr-btn" data-mr="save-variant">Save as Variant</button>' +
      '<button type="button" class="mr-btn mr-primary" data-mr="execute">' + PLAY + " Execute</button></div></div>" +
    '<div class="mr-card"><div class="mr-title">Planning Scope</div><div class="mr-body">' + groups +
      '<div class="mr-group"><div class="mr-lab">Material Scope</div><div class="mr-half">' + select("scope", SCOPES, "Select scope") + "</div></div></div></div>" +
    '<div class="mr-card"><div class="mr-title">Also to be Included in Planning</div><div class="mr-body mr-checks">' + CHECKS.map(check).join("") + "</div></div>" +
    '<div class="mr-card"><div class="mr-title">Control Parameters</div><div class="mr-body">' +
      '<div class="mr-two"><div><div class="mr-lab">Scheduling</div>' + select("sched", SCHEDULING, "Select scheduling") + "</div>" +
      '<div><div class="mr-lab">Planning Mode <span class="mr-req">*</span></div>' + select("mode", MODES, "Select planning mode") + "</div></div>" +
      '<div class="mr-group"><div class="mr-lab">Name for Performance Log</div><input type="text" data-mr-in="logname"></div>' +
      '<div class="mr-checks two">' + CHECKS2.map(check).join("") + "</div></div></div>" +
    "</div>";

  const $m = $(page.main);
  $m.html(html);
  $m.find("[data-mr-in='scope']").val(SCOPES[0]);

  const ctl = {};
  const multi = {};
  GROUPS.forEach(function (g) {
    if (g[3] !== "Link") return;
    ["from", "to"].forEach(function (end) {
      const label = g[2] + (end === "to" ? " (to)" : "");
      ctl[g[0] + "-" + end] = frappe.ui.form.make_control({
        parent: $m.find("[data-mr='" + g[0] + "-" + end + "']"),
        df: { fieldtype: "Link", options: g[4], fieldname: g[0] + "_" + end, label: label, placeholder: label },
        render_input: true,
      });
    });
  });

  function form() {
    const f = { fields: {}, checks: {}, multi: multi };
    Object.keys(ctl).forEach(function (k) { f.fields[k] = ctl[k].get_value() || ""; });
    $m.find("[data-mr-in]").each(function () {
      const k = $(this).attr("data-mr-in");
      if (k !== "variant") f.fields[k] = $(this).val();
    });
    $m.find("[data-mr-check]").each(function () { f.checks[$(this).attr("data-mr-check")] = this.checked; });
    return f;
  }
  function mark() {
    $m.find("[data-mr-multi]").each(function () {
      $(this).toggleClass("on", !!multi[$(this).attr("data-mr-multi")]);
    });
  }
  function apply(f) {
    const v = f.fields || {};
    Object.keys(ctl).forEach(function (k) { ctl[k].set_value(v[k] || ""); });
    $m.find("[data-mr-in]").each(function () {
      const k = $(this).attr("data-mr-in");
      if (k !== "variant" && v[k] !== undefined) $(this).val(v[k]);
    });
    $m.find("[data-mr-check]").each(function () { this.checked = !!(f.checks || {})[$(this).attr("data-mr-check")]; });
    Object.keys(multi).forEach(function (k) { delete multi[k]; });
    Object.assign(multi, f.multi || {});
    mark();
  }
  function variants() {
    try { return JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { return {}; }
  }
  function listVariants() {
    const names = Object.keys(variants()).map(function (n) { return frappe.utils.escape_html(n); });
    $m.find("[data-mr-in='variant']").html(opts(names, "Get Variant"));
  }
  listVariants();

  $m.on("change", "[data-mr-in='variant']", function () {
    const f = variants()[$(this).val()];
    if (f) apply(f);
  });
  $m.on("click", "[data-mr='save-variant']", function () {
    frappe.prompt([{ fieldname: "n", fieldtype: "Data", label: __("Variant name"), reqd: 1 }], function (r) {
      const all = variants();
      all[String(r.n).trim()] = form();
      try { localStorage.setItem(KEY, JSON.stringify(all)); } catch (e) {}
      listVariants();
      frappe.show_alert({ message: __("Variant {0} saved", [r.n]), indicator: "green" });
    }, __("Save as Variant"), __("Save"));
  });
  $m.on("click", "[data-mr-multi]", function () {
    const k = $(this).attr("data-mr-multi");
    frappe.prompt([{ fieldname: "v", fieldtype: "Small Text", label: __("Values, one per line"), default: (multi[k] || []).join("\n") }], function (r) {
      const list = String(r.v || "").split("\n").map(function (s) { return s.trim(); }).filter(Boolean);
      if (list.length) multi[k] = list; else delete multi[k];
      mark();
    }, __("Multiple selection"), __("Apply"));
  });
  $m.on("click", "[data-mr='execute']", function () {
    if (!form().fields.mode) {
      frappe.msgprint({ title: __("Planning Mode is required"), message: __("Select a planning mode before executing."), indicator: "red" });
      return;
    }
    frappe.msgprint({
      title: __("MRP Run"),
      indicator: "orange",
      message: __("The scope and parameters are valid. The planning engine is not connected yet, so no planned orders were created."),
    });
  });
};
