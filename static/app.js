"use strict";
const $ = (id) => document.getElementById(id),
  token = document.querySelector("meta[name=seedselect-token]").content;
const titles = {
  recommend: "Crop recommendation",
  weather: "Weather & risk",
  market: "Market & yield",
  farm: "Farmer records",
  models: "Model health",
};
const pct = (v) => (v == null ? "—" : (Number(v) * 100).toFixed(2) + "%");
const fmt = (v) =>
  v == null || v === ""
    ? "—"
    : typeof v === "number"
      ? Number(v.toFixed(3)).toLocaleString("en-IN")
      : String(v);
const make = (tag, content, cls) => {
  const e = document.createElement(tag);
  if (content !== undefined) e.textContent = content;
  if (cls) e.className = cls;
  return e;
};
const reset = (el, cls = "") => {
  el.replaceChildren();
  el.className = cls;
};
const message = (id, msg, cls = "result") => {
  const el = $(id);
  reset(el, cls);
  el.textContent = msg;
};
const readForm = (form) => Object.fromEntries(new FormData(form).entries());
function textP(parent, msg, cls = "help") {
  parent.append(make("p", msg, cls));
}
async function api(url, body, method = "POST") {
  const options = { method, headers: { "X-SeedSelect-Token": token } };
  if (method !== "GET") {
    if (body instanceof FormData) options.body = body;
    else {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(body || {});
    }
  }
  const res = await fetch(url, options);
  if (res.status === 401) { location.href = "/login"; throw Error("Please sign in again."); }
  let d;
  try {
    d = await res.json();
  } catch {
    throw Error("Server returned an unexpected response. Check the terminal.");
  }
  if (!res.ok) throw Error(d.error || "Request failed.");
  return d;
}
async function busy(btn, label, fn) {
  const old = btn.textContent;
  btn.disabled = true;
  btn.textContent = label;
  try {
    await fn();
  } finally {
    btn.disabled = false;
    btn.textContent = old;
  }
}
function table(parent, rows, cols) {
  if (!rows.length) {
    textP(parent, "No matching records.");
    return;
  }
  const wrap = make("div", undefined, "table-scroll"),
    t = make("table"),
    head = make("thead"),
    h = make("tr");
  for (const [, label] of cols) h.append(make("th", label));
  head.append(h);
  t.append(head);
  const b = make("tbody");
  for (const row of rows) {
    const tr = make("tr");
    for (const [key, , format] of cols)
      tr.append(make("td", format ? format(row[key], row) : fmt(row[key])));
    b.append(tr);
  }
  t.append(b);
  wrap.append(t);
  parent.append(wrap);
}
function bars(parent, items) {
  for (const it of items) {
    const row = make("div", undefined, "score-row"),
      top = make("div", undefined, "score-top"),
      track = make("div", undefined, "bar-track"),
      fill = make("div", undefined, "bar-fill");
    top.append(make("span", it.label), make("strong", pct(it.score)));
    fill.style.width = Math.max(0, Math.min(100, Number(it.score) * 100)) + "%";
    track.append(fill);
    row.append(top, track);
    parent.append(row);
  }
}
function trendChart(parent, series, keys, unit) {
  const data = series.filter((r) =>
    keys.some((k) => r[k.key] != null && Number.isFinite(Number(r[k.key]))),
  );
  if (!data.length) {
    textP(parent, "No numeric observations for these filters.");
    return;
  }
  const max = Math.max(
    1,
    ...data.flatMap((r) => keys.map((k) => Number(r[k.key]) || 0)),
  );
  const legend = make("div", undefined, "actions");
  keys.forEach((k, i) => {
    const label = make("span", k.label, "tag neutral");
    label.style.borderLeft =
      "4px solid " + ["#397e51", "#d39945", "#5e85b0"][i];
    legend.append(label);
  });
  parent.append(legend);
  const area = make("div", undefined, "trend-area");
  const plot = make("div", undefined, "trend-plot");
  plot.style.gridTemplateColumns =
    "repeat(" + data.length + ", minmax(28px, 1fr))";
  for (const r of data) {
    const col = make("div", undefined, "trend-col"),
      st = make("div", undefined, "trend-stack");
    keys.forEach((k, i) => {
      const val = r[k.key];
      const b = make("div", undefined, "trend-bar");
      b.style.height =
        (val == null ? 0 : Math.max(0, (Number(val) / max) * 100)) + "%";
      b.style.background = ["#397e51", "#d39945", "#5e85b0"][i];
      b.title = k.label + ": " + fmt(val) + " " + unit;
      st.append(b);
    });
    const name = make("span", String(r.period), "trend-label");
    col.append(st, name);
    plot.append(col);
  }
  area.append(plot);
  parent.append(area);
  textP(parent, "Unit: " + unit + " · hover over bars for values.");
}
function activate(page) {
  if (!titles[page]) page = "recommend";
  document
    .querySelectorAll(".page")
    .forEach((e) => e.classList.toggle("visible", e.id === page));
  document
    .querySelectorAll(".nav")
    .forEach((e) => e.classList.toggle("active", e.dataset.page === page));
  $("pageTitle").textContent = titles[page];
  history.replaceState(null, "", "#" + page);
  if (page === "models") loadStatus();
}
document
  .querySelectorAll(".nav")
  .forEach((b) => b.addEventListener("click", () => activate(b.dataset.page)));
document.querySelector(".brand").addEventListener("click", (e) => {
  e.preventDefault();
  activate("recommend");
});
activate(location.hash.slice(1) || "recommend");
let soilSource = "manual",
  previewURL = null;
function setSoilSource(source) {
  soilSource = source;
  $("soilSource").textContent =
    source === "manual" ? "Manual selection" : "Image model";
  $("soilSource").className =
    "tag " + (source === "manual" ? "neutral" : "good");
}
$("soilSelect").addEventListener("change", () => setSoilSource("manual"));
$("soilImage").addEventListener("change", () => {
  if (previewURL) URL.revokeObjectURL(previewURL);
  const file = $("soilImage").files[0];
  if (file) {
    previewURL = URL.createObjectURL(file);
    $("imagePreview").src = previewURL;
    $("imagePreview").hidden = false;
    $("uploadLabel").hidden = true;
  } else {
    $("imagePreview").hidden = true;
    $("uploadLabel").hidden = false;
  }
  setSoilSource("manual");
  message("soilResult", "Classify the selected photograph.");
});
$("classifyBtn").addEventListener("click", async () => {
  await busy($("classifyBtn"), "Classifying…", async () => {
    try {
      if (!$("soilImage").files[0]) throw Error("Choose a soil image first.");
      const fd = new FormData();
      fd.append("image", $("soilImage").files[0]);
      const d = await api("/api/soil", fd);
      const out = $("soilResult");
      reset(out, "result");
      const tag = make(
        "span",
        d.soil + " · " + pct(d.score),
        "tag " + (d.needs_review ? "warn" : "good"),
      );
      out.append(tag);
      if (d.needs_review) {
        setSoilSource("manual");
        textP(
          out,
          "Review required. Manually confirm the correct soil category before generating recommendations.",
          "notice",
        );
      } else {
        $("soilSelect").value = d.soil;
        setSoilSource("image_model");
      }
      if (d.black_score != null)
        textP(out, "Binary model: black soil score " + pct(d.black_score));
      if (d.binary_note) textP(out, d.binary_note);
      if (d.disagreement)
        textP(out, "Binary and multiclass predictions disagree.", "notice");
      bars(
        out,
        Object.entries(d.probabilities)
          .sort((a, b) => b[1] - a[1])
          .map(([label, score]) => ({ label, score })),
      );
      textP(out, d.note);
    } catch (e) {
      setSoilSource("manual");
      message("soilResult", e.message, "error");
    }
  });
});
$("numericEnabled").addEventListener("change", () => {
  const on = $("numericEnabled").checked;
  $("numericFields").hidden = !on;
  $("numericFields")
    .querySelectorAll("input")
    .forEach((el) => {
      el.disabled = !on;
      el.required = on;
    });
});
$("recommendForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  await busy($("recommendBtn"), "Generating…", async () => {
    const f = readForm(e.target),
      features = {};
    if ($("numericEnabled").checked)
      for (const key of [
        "N",
        "P",
        "K",
        "temperature",
        "humidity",
        "ph",
        "rainfall",
      ])
        features[key] = f[key];
    message("cropResult", "Computing recommendations…", "empty");
    message(
      "varietyResult",
      "Matching seed varieties for your location…",
      "empty",
    );
    message("experienceResult", "Checking prior records…", "empty");
    try {
      const d = await api("/api/recommend", {
        state: f.state,
        season: f.season,
        soil: f.soil,
        soil_source: soilSource,
        farmer_id: f.farmer_id,
        features,
        use_experience: $("experienceEnabled").checked,
      });
      const cr = $("cropResult");
      reset(cr);
      if (d.numeric_predictions.length) {
        bars(
          cr,
          d.numeric_predictions.map((p) => ({ label: p.crop, score: p.score })),
        );
        textP(cr, d.numeric_model);
        textP(
          cr,
          "Model scores rank crop candidates; confirm field suitability locally.",
        );
      } else
        textP(
          cr,
          "Numeric prediction is off. Showing region and season matches.",
        );
      d.warnings.forEach((w) => textP(cr, w, "notice"));
      const vr = $("varietyResult");
      reset(vr);
      textP(vr, d.soil + " · " + d.state + " · " + d.season);
      textP(vr, d.coverage_note, "notice");
      if (d.experience_ranking)
        textP(
          vr,
          "Ranking combines regional guidance, recorded farmer experience (when available), and crop model scores.",
        );
      for (const item of d.varieties) {
        const c = make("div", undefined, "variety");
        c.append(make("strong", item.crop_variety + " · " + item.crop));
        c.append(
          make(
            "p",
            item.data_status === "source_backed_region_soil_inferred"
              ? "Regional advisory"
              : "Curated guidance · local review",
            "tag neutral",
          ),
        );
        if (item.crop_model_score != null)
          textP(c, "Numeric crop model score: " + pct(item.crop_model_score));
        const details = make("details", undefined, "source-details");
        details.append(make("summary", "Recommendation basis & source"));
        textP(details, item.recommendation_basis);
        textP(details, item.validation_note);
        if (item.past_experience)
          textP(
            c,
            "Your prior records: " +
              item.past_experience.number_of_seasons +
              " seasons; median yield " +
              fmt(item.past_experience.median_yield_kg_ha) +
              " kg/ha.",
          );
        if (item.prior_feedback)
          textP(
            c,
            "Prior adopted feedback: " +
              item.prior_feedback.feedback_count +
              " ratings, mean " +
              fmt(item.prior_feedback.mean_rating) +
              "/5.",
          );
        if (item.source_url && /^https?:\/\//i.test(item.source_url)) {
          const a = make("a", "View source ↗");
          a.href = item.source_url;
          a.target = "_blank";
          a.rel = "noopener noreferrer";
          details.append(a);
        }
        c.append(details);
        vr.append(c);
      }
      const ex = $("experienceResult");
      reset(ex);
      if (d.experience.length)
        table(ex, d.experience, [
          ["crop", "Crop"],
          ["number_of_seasons", "Past seasons"],
          ["median_yield_kg_ha", "Median kg/ha"],
          ["past_failure_fraction", "Past failure fraction", pct],
        ]);
      else
        textP(
          ex,
          "No matching prior consented observations for this farmer, state, soil and season.",
        );
      textP(
        ex,
        "Past failure fraction is descriptive, not a predictive probability.",
      );
      for (const formId of ["historyForm", "feedbackForm"]) {
        const form = $(formId);
        if (f.farmer_id) form.elements.farmer_id.value = f.farmer_id;
        form.elements.state.value = f.state;
        form.elements.soil_type.value = f.soil;
        form.elements.season.value = f.season;
      }
      if (d.varieties.length) {
        $("feedbackForm").elements.recommended_crop.value = d.varieties[0].crop;
        $("feedbackForm").elements.recommended_variety.value =
          d.varieties[0].crop_variety;
      } else {
        $("feedbackForm").elements.recommended_crop.value =
          d.numeric_predictions[0]?.crop || "";
        $("feedbackForm").elements.recommended_variety.value = "";
      }
      if (f.farmer_id) $("recordForm").elements.farmer_id.value = f.farmer_id;
      loadStatus();
    } catch (err) {
      message("cropResult", err.message, "error");
      message(
        "varietyResult",
        "No current recommendation. Correct the inputs and retry.",
        "empty",
      );
      message("experienceResult", "No current experience result.", "empty");
    }
  });
});
function setCoords() {
  const opt = $("locSelect").selectedOptions[0];
  if (opt.dataset.lat) {
    $("lat").value = opt.dataset.lat;
    $("lon").value = opt.dataset.lon;
  }
}
$("locSelect").addEventListener("change", setCoords);
setCoords();
["lat", "lon"].forEach((id) =>
  $(id).addEventListener("input", () => {
    $("locSelect").value = "custom";
  }),
);
$("weatherForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = e.target.querySelector("button[type=submit]");
  await busy(btn, "Fetching weather…", async () => {
    try {
      message("weatherError", "Retrieving forecast and historical weather…");
      message("forecast", "Loading forecast…", "empty");
      message("historyChart", "Loading historical data…", "empty");
      message("risk", "Waiting for actual weather response…", "empty");
      $("weatherTag").textContent = "Updating";
      const d = await api("/api/weather", readForm(e.target));
      message(
        "weatherError",
        d.notes.join(" ") || d.source,
        d.notes.length ? "notice" : "success",
      );
      $("weatherTag").textContent =
        d.status === "live" ? "Live forecast" : "Unavailable";
      $("weatherTag").className =
        "tag " + (d.status === "live" ? "good" : "warn");
      const forecast = $("forecast");
      reset(forecast);
      if (d.forecast.length) {
        const grid = make("div", undefined, "forecast-grid");
        for (const day of d.forecast) {
          const c = make("div", undefined, "day");
          c.append(
            make("span", day.date),
            make("strong", fmt(day.temperature_mean_c) + " °C"),
            make(
              "span",
              "Min " +
                fmt(day.temperature_min_c) +
                "° / max " +
                fmt(day.temperature_max_c) +
                "°",
            ),
            make("span", "Rain " + fmt(day.rainfall_mm) + " mm"),
            make("span", "Humidity " + fmt(day.humidity_mean_pct) + "%"),
          );
          grid.append(c);
        }
        forecast.append(grid);
      } else textP(forecast, "No actual forecast received.");
      const h = $("historyChart");
      reset(h);
      textP(h, d.historical_years + " baseline · " + d.source);
      trendChart(
        h,
        d.history_summary.map((r) => ({
          period: [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
          ][r.month - 1],
          value: r.median_monthly_rainfall_mm,
        })),
        [{ key: "value", label: "Median monthly rainfall" }],
        "mm",
      );
      const risk = $("risk");
      reset(risk);
      for (const msg of d.alerts) textP(risk, msg, "notice");
      textP(risk, d.risk_note);
    } catch (err) {
      message("weatherError", err.message, "error");
      message("forecast", "Weather unavailable.", "empty");
      message("historyChart", "No current history.", "empty");
      message("risk", "No current risk indicators.", "empty");
      $("weatherTag").textContent = "Unavailable";
    }
  });
});
/* Real Market & Yield: no synthetic observations in the dashboard. */
if ($("demoToggle")) {
  $("demoToggle").checked = false;
  $("demoToggle").disabled = true;
  const label = $("demoToggle").closest("label");
  if (label) label.hidden = true;
}
const marketIntro = document.querySelector("#market .intro p");
if (marketIntro)
  marketIntro.textContent =
    "Live government mandi prices, saved price history and imported actual production or buyer-demand records. Forecasts require sufficient dated observations.";

$("marketKind").addEventListener("change", () => {
  $("schemaLink").href = "/api/template/" + $("marketKind").value;
});

const marketStatuses = {
  live: "Government API records",
  cached: "Previously fetched government records",
  user_imported: "Imported observations",
  not_configured: "API key not configured",
  no_records: "No matching records",
  not_available: "Dataset not imported",
  unavailable: "Government API unavailable",
};

function renderMarket(d, kind) {
  const status = d.status || "unavailable";
  const good = ["live", "user_imported"].includes(status);
  message("marketMessage", d.note || "", good ? "success" : "notice");
  $("marketTag").textContent =
    marketStatuses[status] || status.replaceAll("_", " ");
  $("marketTag").className = "tag " + (good ? "good" : "warn");

  const c = $("marketChart");
  reset(c);
  const keys = [
    {
      key: "value",
      label:
        kind === "market"
          ? "Observed median modal price"
          : kind === "production"
            ? "Observed yield"
            : "Buyer demand",
    },
  ];
  const unit =
    kind === "market"
      ? "INR/quintal"
      : kind === "production"
        ? "tonnes/ha"
        : "kg";
  if (kind === "demand") {
    keys.push(
      { key: "market_arrivals_kg", label: "Market arrivals" },
      { key: "quantity_sold_kg", label: "Sold" },
    );
  }
  trendChart(c, d.series || [], keys, unit);
  if (d.prediction) {
    const p = d.prediction;
    const estimate =
      p.estimated_modal_price_inr_per_quintal != null
        ? "Experimental price estimate for " +
          p.date +
          ": ₹" +
          fmt(p.estimated_modal_price_inr_per_quintal) +
          "/quintal"
        : "Experimental yield estimate for " +
          p.year +
          ": " +
          fmt(p.estimated_yield_tonnes_per_ha) +
          " tonnes/ha";
    textP(c, estimate, "notice");
    textP(
      c,
      p.warning || "Experimental estimate, not a validated forecast.",
      "notice",
    );
  } else if (d.prediction_note) {
    textP(c, d.prediction_note, "notice");
  }

  const r = $("marketRecords");
  reset(r);
  const cols =
    kind === "market"
      ? [
          ["date", "Arrival date"],
          ["state", "State"],
          ["district", "District"],
          ["market", "Market"],
          ["crop", "Commodity"],
          ["variety", "Variety"],
          ["grade", "Grade"],
          ["min_price_inr_per_quintal", "Min ₹/q"],
          ["max_price_inr_per_quintal", "Max ₹/q"],
          ["modal_price_inr_per_quintal", "Modal ₹/q"],
        ]
      : kind === "demand"
        ? [
            ["month", "Month"],
            ["city", "City"],
            ["crop", "Crop"],
            ["buyer_requested_kg", "Requested kg"],
            ["market_arrivals_kg", "Arrivals kg"],
            ["quantity_sold_kg", "Sold kg"],
          ]
        : [
            ["year", "Year"],
            ["state", "State"],
            ["district", "District"],
            ["crop", "Crop"],
            ["season", "Season"],
            ["production_tonnes", "Production (t)"],
            ["area_ha", "Area (ha)"],
            ["yield_tonnes_per_ha", "Yield (t/ha)"],
          ];
  table(r, d.rows || [], cols);
}

let marketRequestActive = false;
async function requestMarket(button, endpoint, data, kind) {
  if (marketRequestActive) return;
  marketRequestActive = true;
  const trendButton = $("marketForm").querySelector("button[type=submit]");
  const liveButton = $("liveMandi");
  const oldText = button.textContent;
  trendButton.disabled = true;
  liveButton.disabled = true;
  button.textContent = "Retrieving data…";
  message("marketChart", "Loading observed data…", "empty");
  message("marketRecords", "Loading records…", "empty");
  $("marketTag").textContent = "Updating";
  try {
    const d = await api(endpoint, data);
    renderMarket(d, kind);
  } catch (err) {
    message("marketMessage", err.message, "error");
    message("marketChart", "No current results.", "empty");
    message("marketRecords", "No current results.", "empty");
    $("marketTag").textContent = "Unavailable";
    $("marketTag").className = "tag warn";
  } finally {
    marketRequestActive = false;
    button.textContent = oldText;
    trendButton.disabled = false;
    liveButton.disabled = false;
  }
}

$("marketForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = readForm(e.target);
  await requestMarket(
    e.target.querySelector("button[type=submit]"),
    "/api/analytics",
    { ...form, demo: false },
    form.kind,
  );
});

$("liveMandi").addEventListener("click", async () => {
  $("marketKind").value = "market";
  $("schemaLink").href = "/api/template/market";
  await requestMarket(
    $("liveMandi"),
    "/api/market",
    {
      state: $("marketState").value,
      crop: $("marketCrop").value,
      district: $("marketDistrict").value.trim(),
    },
    "market",
  );
});

if ($("importForm")) $("importForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = e.target.querySelector("button[type=submit]");
  await busy(btn, "Importing…", async () => {
    try {
      const fd = new FormData(e.target);
      fd.set("confirm", "yes");
      const d = await api("/api/import", fd);
      message(
        "importMsg",
        "Imported " + d.rows + " user-provided observations.",
        "success",
      );
      if ($("demoToggle")) $("demoToggle").checked = false;
      $("marketKind").value = fd.get("kind");
      $("schemaLink").href = "/api/template/" + fd.get("kind");
      $("marketForm").requestSubmit();
    } catch (err) {
      message("importMsg", err.message, "error");
    }
  });
});
for (const [id, endpoint, msg] of [
  ["historyForm", "/api/history", "historyMsg"],
  ["feedbackForm", "/api/feedback", "feedbackMsg"],
]) {
  $(id).addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector("button[type=submit]");
    await busy(btn, "Saving…", async () => {
      try {
        const d = readForm(e.target);
        d.consent = e.target.elements.consent.checked;
        await api(endpoint, d);
        message(msg, "Saved to your MongoDB account.", "success");
        $("recordForm").requestSubmit();
        $("recordForm").elements.farmer_id.value = d.farmer_id;
        loadStatus();
      } catch (err) {
        message(msg, err.message, "error");
      }
    });
  });
}
$("recordForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = readForm(e.target).farmer_id;
  try {
    const d = await api(
      "/api/records",
      null,
      "GET",
    );
    const out = $("savedRecords");
    reset(out);
    out.append(make("h4", "Harvest records"));
    table(out, d.history, [
      ["year", "Year"],
      ["season", "Season"],
      ["crop", "Crop"],
      ["soil_type", "Soil"],
      ["harvest_kg", "Harvest kg"],
      ["outcome", "Outcome"],
    ]);
    out.append(make("h4", "Feedback"));
    table(out, d.feedback, [
      ["recommended_crop", "Crop"],
      ["rating_1_to_5", "Rating"],
      ["adopted", "Adopted"],
      ["observed_outcome", "Outcome"],
      ["feedback_text", "Feedback"],
    ]);
  } catch (err) {
    message("savedRecords", err.message, "error");
  }
});
for (const [id, kind] of [
  ["downloadHistory", "history"],
  ["downloadFeedback", "feedback"],
]) {
  $(id).addEventListener("click", () => {
    const farmer = $("recordForm").elements.farmer_id.value.trim();
    if (!farmer) {
      message("savedRecords", "Enter your farmer ID first.", "error");
      return;
    }
    location.href =
      "/api/export/" + kind;
  });
}
async function loadStatus() {
  try {
    const d = await api("/api/status", null, "GET");
    const banner = $("modelBanner");
    banner.textContent = d.soil_cloud_configured
      ? d.soil_files_present
        ? "Cloud soil inference configured. Uploaded soil photos are preprocessed locally and pixels are sent to your HTTPS service."
        : "Cloud configured. Install the matching soil model artifacts locally."
      : d.soil_ready_for_attempt
        ? "Soil model files and runtime package detected. Upload a soil photo to classify."
        : "Soil model not ready. Install your Colab artifacts and LiteRT; manual soil selection and other features are available.";
    banner.className = "banner" + (d.soil_ready_for_attempt ? "" : " caution");
    const md = $("modelDetails");
    reset(md, "status-list");
    const rows = [
      [
        "Multi-class soil model",
        d.soil_files_present ? "Files detected" : "Artifact required",
      ],
      [
        "Soil inference",
        d.soil_cloud_configured
          ? "Cloud API configured"
          : d.soil_runtime_present
            ? "Local package detected"
            : "Install requirements-soil.txt",
      ],
      [
        "Binary soil model",
        d.binary_file_present ? "File detected" : "Artifact required",
      ],
      ["Crop ML model", d.crop_origin],
      [
        "Market API key",
        d.market_key_configured
          ? "Configured (availability not verified)"
          : "Not configured",
      ],
      [
        "Farmer records",
        d.real_history_records +
          " harvests · " +
          d.real_feedback_records +
          " feedback",
      ],
    ];
    for (const [name, value] of rows) {
      const c = make("div", undefined, "status-item");
      c.append(make("span", name), make("strong", value));
      md.append(c);
    }
    const met = $("metricsTable");
    reset(met);
    if (d.imported_metrics.length)
      table(met, d.imported_metrics, [
        ["model", "Model"],
        ["test_rows", "Test rows"],
        ["accuracy", "Test accuracy", pct],
        ["macro_f1", "Macro F1", pct],
        ["evaluation_protocol", "Protocol"],
      ]);
    else {
      textP(
        met,
        "Prior notebook evaluation — current model metrics are not installed.",
        "notice",
      );
      table(met, d.prior_notebook_metrics, [
        ["model", "Model"],
        ["test_rows", "Test rows"],
        ["accuracy", "Test accuracy", pct],
        ["macro_f1", "Macro F1", pct],
        ["evaluation_protocol", "Protocol"],
      ]);
    }
    if (d.crop_metrics)
      textP(
        met,
        "Locally trained " +
          d.crop_metrics.model +
          ": " +
          pct(d.crop_metrics.test_accuracy) +
          " on " +
          d.crop_metrics.test_rows +
          " test rows. " +
          d.crop_metrics.scope,
      );
  } catch (err) {
    message(
      "modelBanner",
      "Server status unavailable. " + err.message,
      "banner caution",
    );
  }
}
$("profileForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = e.target.querySelector("button[type=submit]");
  await busy(btn, "Saving…", async () => {
    try {
      const d = await api("/api/profile", readForm(e.target));
      $("experienceLabel").textContent = d.experience_label;
      message("profileMsg", "Experience saved to your account.", "success");
    } catch (err) { message("profileMsg", err.message, "error"); }
  });
});
$("refreshStatus").addEventListener("click", loadStatus);
loadStatus();
