frappe.pages["packing"].on_page_load = function (wrapper) {
  const page = frappe.ui.make_app_page({
    parent: wrapper,
    title: __("Packing"),
    single_column: true,
  });


  const CHK =
    '<svg class="pk-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.8 2.8L16 9.8"/></svg>';

  function field(label, value) {
    return '<div class="pk-field"><label>' + label + '</label><input type="text" value="' + value + '"></div>';
  }
  function matRow(item, lot, qty) {
    return "<tr><td>" + item + "</td><td>" + lot + '</td><td class="num">' + qty +
      '</td><td class="stock">' + CHK + "OK</td></tr>";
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
          field("Bulk lot", "BN-COF-2611-01 · Coffee Powder (Bulk)") +
          field("Customer order", "SO-0042 · City Distributors") +
        "</div>" +
        '<div class="pk-ok-line">' + CHK + "898 kg available in Raw Material Store · expires 12 Aug 2027</div>" +
      "</div>" +
      '<div class="pk-card"><div class="pk-head"><div class="pk-title">Pack and quantity</div></div>' +
        '<div class="pk-row c3">' +
          field("Pack size", "5 g sachet") + field("Quantity", "20,000 sachets") + field("Boxes", "400 boxes of 50") +
        "</div>" +
        '<div class="pk-row c3">' +
          field("Packing line", "Sachet Packing Machine 1") + field("Shift", "Shift A") + field("Operator", "R. Patil") +
        "</div>" +
      "</div>" +
      '<div class="pk-card"><div class="pk-head"><div class="pk-title">Materials needed</div><span class="pk-note">From BOM FG-COF-005</span></div>' +
        '<table class="pk-table"><thead><tr><th>Item</th><th>Lot</th><th>Quantity</th><th>Stock</th></tr></thead><tbody>' +
          matRow("Coffee Powder (Bulk)", "BN-COF-2611-01", "102.0 kg") +
          matRow("Laminate Film Roll", "none", "2,000 m") +
          matRow("Shipper Carton", "none", "400 Nos") +
          matRow("Carton Label", "none", "400 Nos") +
        "</tbody></table>" +
        '<div class="pk-cost">Estimated cost per 1,000 sachets: Rs 3,155</div>' +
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

  $(page.main).html(html);

  $(page.main).on("click", ".pk-seg button", function () {
    $(this).addClass("on").siblings().removeClass("on");
  });
  $(page.main).on("click", "[data-pk='save']", function () {
    frappe.show_alert({ message: __("Draft saved"), indicator: "green" });
  });
  $(page.main).on("click", "[data-pk='complete']", function () {
    frappe.show_alert({ message: __("Run completed. Printing 400 labels"), indicator: "green" });
  });
  $(page.main).on("click", "[data-pk='print']", function () {
    frappe.show_alert({ message: __("Printing 400 labels"), indicator: "green" });
  });
};
