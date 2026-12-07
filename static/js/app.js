const T = {
  hi: {
    title: "किसान दृष्टि 2.0",
    subtitle: "फसल स्वास्थ्य एवं रोग पूर्व-चेतावनी प्रणाली (AIML)",
    tab_photo: "📷 पत्ती जांच",
    tab_risk: "🌦️ मौसम खतरा",
    tab_ask: "💬 किसान AI",
    tab_guide: "📚 रोग निर्देशिका",
    photo_tip: "एक पत्ती की दिन की रोशनी में, पास से साफ़ फोटो लें। सटीक परिणाम के लिए नीचे अपनी फसल भी चुन सकते हैं।",
    scan_crop_label: "अपनी फसल चुनें (वैकल्पिक / स्वतः पहचान)",
    take_photo: "📸 फोटो खींचें या चुनें",
    test_samples: "तुरंत परीक्षण करें (डेमो पत्तियां):",
    sample_healthy: "🌱 स्वस्थ पत्ती",
    sample_rust: "🌾 पीला रतुआ (गेहूं)",
    sample_blight: "🥔 पछेती झुलसा (आलू)",
    sample_spot: "🍅 जीवाणु धब्बा (टमाटर)",
    check: "रोग की जांच करें",
    crop: "फसल चुनें",
    stage: "फसल की विकास अवस्था",
    loc: "राजस्थान का नज़दीकी ज़िला / शहर",
    risk_hint: "ICAR मानकों एवं Open-Meteo मौसम पूर्वानुमान पर आधारित 7-दिवसीय मौसम रिपोर्ट व रोग जोखिम विश्लेषण।",
    check_risk: "अगले 7 दिन की मौसम रिपोर्ट व रोग खतरा देखें",
    speak: "🎙️ बोलकर पूछें",
    send: "भेजें",
    type_q: "या अपनी समस्या यहां टाइप करें…",
    loading: "विश्लेषण हो रहा है, कृपया रुकें…",
    listen: "सुन रहा हूं… बोलिए",
    detected_crop: "फसल",
    disease_type: "रोग का प्रकार",
    confidence: "मॉडल का भरोसा",
    severity: "संक्रमण की मात्रा (गंभीरता)",
    sev: { low: "कम (माइल्ड)", moderate: "मध्यम", high: "ज़्यादा (गंभीर)", none: "—", unknown: "अज्ञात" },
    healthy_pill: "स्वस्थ",
    cause: "रोग का कारण एवं मौसम अनुकूलता",
    instructions_title: "समस्या समाधान के निर्देश (कदम-दर-कदम)",
    fertilizer_title: "उर्वरक एवं खाद सलाह (क्या डालें / क्या रोकें)",
    action: "नियंत्रण एवं ICAR सलाह",
    photo: "मूल पत्ती फोटो",
    focus: "Grad-CAM ध्यान केंद्र (मॉडल ने यहां देखा)",
    read: "🔊 बोलकर सुनाएं",
    uncertain: "पक्का पता नहीं चला। कृपया एक पत्ती की साफ़, पास से फोटो फिर लें।",
    closest: "संभावित निकटतम अनुमान",
    risk_lvl: { Low: "कम खतरा (Low)", Medium: "मध्यम खतरा (Medium)", High: "चेतावनी: ज़्यादा खतरा (High)" },
    why: "मौसम अनुकूलता के कारण (ICAR मानक):",
    watch: "निगरानी योग्य मुख्य रोग:",
    weather_today: "आज की मौसम रिपोर्ट",
    forecast_title: "7-दिवसीय मौसम रिपोर्ट एवं रोग जोखिम",
    wind: "हवा",
    rain_lbl: "बारिश",
    hum_lbl: "नमी",
    heard: "आपका सवाल",
    speech_na: "इस ब्राउज़र में आवाज़ पहचान उपलब्ध नहीं है। Chrome इस्तेमाल करें या लिखकर पूछें।",
    net: "नेटवर्क या सर्वर से संपर्क नहीं हो पाया। पुनः प्रयास करें।",
    chips_title: "त्वरित प्रश्न चुनें:",
    q_spray: "दवा का छिड़काव कब करें?",
    q_water: "सिंचाई की क्या सलाह है?",
    q_fert: "कौन सा खाद और उर्वरक डालें?",
    q_weather: "आज की मौसम रिपोर्ट क्या है?",
    q_kvk: "किसान कॉल सेंटर हेल्पलाइन",
    guide_hint: "प्रमुख फसलों के मुख्य रोग, उनके लक्षण, खाद प्रबंधन एवं ICAR द्वारा अनुमोदित वैज्ञानिक उपचार।",
    guide_cause: "लक्षण / कारण:",
    guide_action: "उपाय:",
    guide_fert: "खाद सलाह:",
    footer_text: "किसान दृष्टि 2.0 | B.Tech CSE AIML 5th Semester Capstone Project | ICAR दिशा-निर्देशों पर आधारित"
  },
  en: {
    title: "KisanDrishti 2.0",
    subtitle: "Predictive Crop Health & Disease Warning System (AIML)",
    tab_photo: "📷 Leaf Scanner",
    tab_risk: "🌦️ Weather Risk",
    tab_ask: "💬 Kisan AI",
    tab_guide: "📚 Disease Guide",
    photo_tip: "Photograph a single leaf close-up in natural daylight. Select your crop below for targeted diagnosis.",
    scan_crop_label: "Select Your Crop (Optional / Auto-Detect)",
    take_photo: "📸 Take or Choose Photo",
    test_samples: "Quick Test with Demo Leaves:",
    sample_healthy: "🌱 Healthy Leaf",
    sample_rust: "🌾 Yellow Rust (Wheat)",
    sample_blight: "🥔 Late Blight (Potato)",
    sample_spot: "🍅 Bacterial Spot (Tomato)",
    check: "Diagnose Leaf",
    crop: "Select Crop",
    stage: "Crop Growth Stage",
    loc: "Nearest District / Town (Rajasthan)",
    risk_hint: "7-day weather report and crop disease risk assessment powered by Open-Meteo & ICAR guidelines.",
    check_risk: "View 7-Day Weather Report & Disease Risk",
    speak: "🎙️ Tap to Speak",
    send: "Send",
    type_q: "Or type your question here…",
    loading: "Analyzing, please wait…",
    listen: "Listening… Speak now",
    detected_crop: "Crop",
    disease_type: "Disease Type",
    confidence: "Model Confidence",
    severity: "Disease Severity Index",
    sev: { low: "Low (<10%)", moderate: "Moderate (10-30%)", high: "High (>30%)", none: "—", unknown: "Unknown" },
    healthy_pill: "Healthy",
    cause: "Etiology & Favourable Weather",
    instructions_title: "Step-by-Step Instructions to Solve",
    fertilizer_title: "Fertilizer & Nutrient Recommendation",
    action: "ICAR Management Advisory",
    photo: "Uploaded Leaf Photo",
    focus: "Grad-CAM Attention Saliency",
    read: "🔊 Read Aloud",
    uncertain: "Diagnosis uncertain. Please capture a well-lit, close-up photo of a single leaf.",
    closest: "Top Candidate Predictions",
    risk_lvl: { Low: "Low Risk (Safe)", Medium: "Medium Risk (Watch)", High: "Alert: High Risk (Action)" },
    why: "Epidemiological Triggers (ICAR Standards):",
    watch: "Primary Disease to Monitor:",
    weather_today: "Today's Weather Report",
    forecast_title: "7-Day Weather Report & Disease Risk Matrix",
    wind: "Wind",
    rain_lbl: "Rain",
    hum_lbl: "Humidity",
    heard: "Your Question",
    speech_na: "Voice recognition is not supported in this browser. Please use Chrome or type.",
    net: "Network or server connection error. Please try again.",
    chips_title: "Quick Question Prompts:",
    q_spray: "When should I spray fungicide?",
    q_water: "What is the irrigation advice?",
    q_fert: "Which fertilizer should I use?",
    q_weather: "What is today's weather report?",
    q_kvk: "Kisan Call Center Helpline",
    guide_hint: "Major crop diseases, symptoms, fertilizer management, and ICAR-recommended treatments.",
    guide_cause: "Cause / Symptoms:",
    guide_action: "Management:",
    guide_fert: "Fertilizer:",
    footer_text: "KisanDrishti 2.0 | B.Tech CSE AIML 5th Semester Capstone Project | Based on ICAR Guidelines"
  }
};

let lang = localStorage.getItem("kisandrishti_lang") || "hi";
const ctx = {};
const $ = id => document.getElementById(id);
const L = () => T[lang];

function applyLang() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i]").forEach(e => {
    if (L()[e.dataset.i]) e.textContent = L()[e.dataset.i];
  });
  document.querySelectorAll("[data-ip]").forEach(e => {
    if (L()[e.dataset.ip]) e.placeholder = L()[e.dataset.ip];
  });

  $("lang-hi").classList.toggle("on", lang === "hi");
  $("lang-en").classList.toggle("on", lang === "en");

  const fill = (id, obj) => {
    const el = $(id);
    if (!el) return;
    const cur = el.value;
    el.innerHTML = Object.entries(obj).map(([k, v]) => `<option value="${k}">${v[lang]}</option>`).join("");
    if (cur && obj[cur]) el.value = cur;
  };
  if (window.KB) {
    if (window.KB.crops) fill("crop", window.KB.crops);
    if (window.KB.scanCrops) fill("scan-crop", window.KB.scanCrops);
    if (window.KB.stages) fill("stage", window.KB.stages);
  }
  renderCropGuide();
}

function setLang(l) {
  lang = l;
  localStorage.setItem("kisandrishti_lang", l);
  applyLang();
}

// ---- Tab Switching ----
document.querySelectorAll(".tabs button").forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll(".tabs button").forEach(b => b.classList.toggle("on", b === btn));
    document.querySelectorAll(".panel").forEach(p => p.classList.toggle("on", p.id === btn.dataset.tab));
  };
});

// ---- Speech Synthesis (TTS) ----
function speak(text) {
  if (!("speechSynthesis" in window)) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.lang = lang === "hi" ? "hi-IN" : "en-IN";
  u.rate = 0.92;
  speechSynthesis.speak(u);
}

// ---- Speech Recognition (STT) ----
function listen() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    $("ask-out").innerHTML = `<div class="err">${L().speech_na}</div>`;
    return;
  }
  const r = new SR();
  r.lang = lang === "hi" ? "hi-IN" : "en-IN";
  r.interimResults = false;

  const mic = $("mic");
  mic.classList.add("live");
  const micSpan = mic.querySelector("[data-i='speak']") || mic.firstElementChild;
  if (micSpan) micSpan.textContent = L().listen;

  r.onresult = e => {
    const transcript = e.results[0][0].transcript;
    sendQ(transcript);
  };
  r.onend = () => {
    mic.classList.remove("live");
    if (micSpan) micSpan.textContent = L().speak;
  };
  r.onerror = () => r.onend();
  r.start();
}

// ---- Chatbot /ask ----
async function sendQ(text) {
  if (!text || !text.trim()) return;
  $("q").value = "";
  try {
    const res = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, lang, context: ctx })
    });
    const d = await res.json();
    $("ask-out").innerHTML = `
      <div class="card">
        <p><b>${L().heard}:</b> <i>"${esc(text)}"</i></p>
        <div style="margin: 0.8rem 0; font-size: 1.05rem; line-height: 1.6;">${esc(d.answer)}</div>
        <button class="say" onclick="speak(this.dataset.t)" data-t="${esc(d.answer)}">${L().read}</button>
      </div>
    `;
    speak(d.answer);
  } catch (err) {
    $("ask-out").innerHTML = `<div class="err">${L().net}</div>`;
  }
}

const esc = s => String(s || "").replace(/[&<>"']/g, c => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
}[c]));

// ---- Leaf Photo Diagnosis ----
let currentFile = null;

$("file").onchange = e => {
  const f = e.target.files[0];
  if (!f) return;
  currentFile = f;
  $("preview").src = URL.createObjectURL(currentFile);
  $("preview-wrap").classList.remove("hidden");
  $("check").classList.remove("hidden");
  $("photo-out").innerHTML = "";
};

// Canvas image downscaler for fast mobile uploads
async function shrink(file, max = 800) {
  const bmp = await createImageBitmap(file);
  const scale = Math.min(1, max / Math.max(bmp.width, bmp.height));
  const c = document.createElement("canvas");
  c.width = Math.round(bmp.width * scale);
  c.height = Math.round(bmp.height * scale);
  c.getContext("2d").drawImage(bmp, 0, 0, c.width, c.height);
  return new Promise(resolve => c.toBlob(resolve, "image/jpeg", 0.9));
}

// Quick demo test leaf loader
async function loadDemoLeaf(filename) {
  try {
    const demoCropMap = { healthy: "auto", rust: "wheat", blight: "potato", spot: "tomato" };
    if ($("scan-crop") && demoCropMap[filename]) {
      $("scan-crop").value = demoCropMap[filename];
    }

    const c = document.createElement("canvas");
    c.width = 224; c.height = 224;
    const ctx2d = c.getContext("2d");
    ctx2d.fillStyle = "#f0f4ee";
    ctx2d.fillRect(0, 0, 224, 224);

    // Leaf blade polygon
    ctx2d.fillStyle = "#2e7d32";
    ctx2d.beginPath();
    ctx2d.moveTo(112, 18);
    ctx2d.lineTo(175, 70);
    ctx2d.lineTo(185, 130);
    ctx2d.lineTo(145, 190);
    ctx2d.lineTo(112, 215);
    ctx2d.lineTo(79, 190);
    ctx2d.lineTo(39, 130);
    ctx2d.lineTo(49, 70);
    ctx2d.closePath();
    ctx2d.fill();

    // Central vein
    ctx2d.strokeStyle = "#4caf50";
    ctx2d.lineWidth = 3;
    ctx2d.beginPath(); ctx2d.moveTo(112, 25); ctx2d.lineTo(112, 210); ctx2d.stroke();

    if (filename === "rust") {
      ctx2d.fillStyle = "#f59e0b";
      for (let x = 85; x <= 140; x += 15) {
        for (let y = 50; y <= 180; y += 14) {
          ctx2d.beginPath(); ctx2d.arc(x, y, 3, 0, 2 * Math.PI); ctx2d.fill();
        }
      }
    } else if (filename === "blight") {
      ctx2d.fillStyle = "#eab308";
      ctx2d.beginPath(); ctx2d.arc(145, 95, 32, 0, 2 * Math.PI); ctx2d.fill();
      ctx2d.fillStyle = "#451a03";
      ctx2d.beginPath(); ctx2d.arc(145, 95, 24, 0, 2 * Math.PI); ctx2d.fill();
      ctx2d.fillStyle = "#eab308";
      ctx2d.beginPath(); ctx2d.arc(80, 145, 26, 0, 2 * Math.PI); ctx2d.fill();
      ctx2d.fillStyle = "#451a03";
      ctx2d.beginPath(); ctx2d.arc(80, 145, 18, 0, 2 * Math.PI); ctx2d.fill();
    } else if (filename === "spot") {
      const pts = [[90, 70], [135, 85], [80, 130], [120, 145], [150, 125], [100, 175]];
      pts.forEach(([cx, cy]) => {
        ctx2d.fillStyle = "#ca8a04";
        ctx2d.beginPath(); ctx2d.arc(cx, cy, 9, 0, 2 * Math.PI); ctx2d.fill();
        ctx2d.fillStyle = "#3f1c08";
        ctx2d.beginPath(); ctx2d.arc(cx, cy, 6, 0, 2 * Math.PI); ctx2d.fill();
      });
    }

    c.toBlob(blob => {
      currentFile = new File([blob], `${filename}_leaf.jpg`, { type: "image/jpeg" });
      $("preview").src = URL.createObjectURL(currentFile);
      $("preview-wrap").classList.remove("hidden");
      $("check").classList.remove("hidden");
      $("photo-out").innerHTML = "";
      checkPhoto();
    }, "image/jpeg");
  } catch (e) {
    console.error(e);
  }
}

async function checkPhoto() {
  if (!currentFile) return;
  const btn = $("check");
  btn.disabled = true;
  btn.textContent = L().loading;
  $("photo-out").innerHTML = `<p style="text-align:center; padding:1rem; color:var(--muted);">${L().loading}</p>`;

  try {
    const fd = new FormData();
    fd.append("image", await shrink(currentFile), "leaf.jpg");
    fd.append("lang", lang);
    const cropVal = $("scan-crop") ? $("scan-crop").value : "";
    if (cropVal && cropVal !== "auto") fd.append("crop", cropVal);

    const res = await fetch("/predict", { method: "POST", body: fd });
    const d = await res.json();

    if (d.status === "error") {
      $("photo-out").innerHTML = `<div class="err">${esc(d.message)}</div>`;
    } else if (d.status === "uncertain") {
      $("photo-out").innerHTML = `
        <div class="card lvl Medium">
          <p style="font-weight:700; color:var(--med);">${L().uncertain}</p>
          <p>${L().confidence}: <b>${d.confidence}%</b></p>
          <h3>${L().closest}</h3>
          <ul class="why">${d.top3.map(t => `<li>${esc(t.name)} — <b>${t.p}%</b></li>`).join("")}</ul>
        </div>
      `;
    } else {
      ctx.disease = {
        crop: d.crop,
        name: d.name,
        disease_type: d.disease_type,
        cause: d.cause,
        action: d.action,
        instructions: d.instructions || [],
        fertilizer: d.fertilizer || ""
      };
      const sevKey = d.severity || "low";
      const sevLabel = (L().sev && L().sev[sevKey]) ? L().sev[sevKey] : sevKey;
      const instText = (d.instructions || []).join(" ");
      const readText = `${d.crop || ""} - ${d.name}. ${d.disease_type || ""}. ${d.cause} ${instText} ${d.fertilizer || ""}`;

      $("photo-out").innerHTML = `
        <div class="card lvl ${d.healthy ? "Low" : sevKey}">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.5rem;">
            <div>
              <h2>${esc(d.name)}</h2>
              <div class="meta-badges">
                ${d.crop ? `<span class="meta-badge">🌱 ${L().detected_crop}: <b>${esc(d.crop)}</b></span>` : ""}
                ${d.disease_type ? `<span class="meta-badge">🏷️ ${L().disease_type}: <b>${esc(d.disease_type)}</b></span>` : ""}
              </div>
            </div>
            <span class="pill ${d.healthy ? "Low" : sevKey}">${d.healthy ? L().healthy_pill : sevLabel}</span>
          </div>
          <p style="margin-top:0.5rem;">${L().confidence}: <b>${d.confidence}%</b></p>
          ${d.healthy ? "" : `<p>${L().severity}: <b>${d.severity_pct != null ? d.severity_pct + "%" : ""}</b> (${sevLabel})</p>`}

          <div class="pair">
            <figure>
              <img src="${URL.createObjectURL(currentFile)}" alt="Original Leaf">
              <figcaption>${L().photo}</figcaption>
            </figure>
            <figure>
              <img src="${d.heatmap}" alt="Grad-CAM Saliency">
              <figcaption>${L().focus}</figcaption>
            </figure>
          </div>

          <h3>${L().cause}</h3>
          <p>${esc(d.cause)}</p>

          ${d.instructions && d.instructions.length ? `
            <h3>📋 ${L().instructions_title}</h3>
            <ol class="inst-list">
              ${d.instructions.map(step => `<li>${esc(step)}</li>`).join("")}
            </ol>
          ` : ""}

          ${d.fertilizer ? `
            <div class="fert-box">
              <h3>🧪 ${L().fertilizer_title}</h3>
              <p>${esc(d.fertilizer)}</p>
            </div>
          ` : ""}

          <h3>${L().action}</h3>
          <p>${esc(d.action)}</p>

          <button class="say" onclick="speak(this.dataset.t)" data-t="${esc(readText)}">${L().read}</button>
          <p class="hint" style="margin-top:1.2rem; font-size:0.85rem;">⚠️ ${esc(d.disclaimer)}</p>
        </div>
      `;
    }
  } catch (err) {
    $("photo-out").innerHTML = `<div class="err">${L().net}</div>`;
  }
  btn.disabled = false;
  btn.textContent = L().check;
}

// ---- 7-Day Weather Risk ----
async function checkRisk() {
  const crop = $("crop").value;
  const stage = $("stage").value;
  const loc = $("loc").value;

  $("risk-out").innerHTML = `<p style="text-align:center; padding:1.2rem; color:var(--muted);">${L().loading}</p>`;

  try {
    const res = await fetch("/risk", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ crop, stage, location: loc, lang })
    });
    const d = await res.json();

    if (d.status === "error") {
      $("risk-out").innerHTML = `<div class="err">${esc(d.message)}</div>`;
      return;
    }

    ctx.risk = { message: d.message, crop: crop, overall: d.overall, weather_summary: d.weather_summary };
    const wd = new Intl.DateTimeFormat(lang === "hi" ? "hi-IN" : "en-IN", { weekday: "short", day: "numeric" });
    const ws = d.weather_summary || {};
    const readText = `${L().risk_lvl[d.overall]}. ${ws.condition || ""}, ${ws.temp ?? ""}°C. ${d.message}`;

    $("risk-out").innerHTML = `
      <div class="card lvl ${d.overall}">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
          <h2><span class="pill ${d.overall}">${L().risk_lvl[d.overall]}</span></h2>
          <span style="font-size:0.9rem; font-weight:700; color:var(--muted);">${esc(loc)} (${esc(crop)})</span>
        </div>

        ${ws.temp != null ? `
          <div class="weather-summary">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem;">
              <strong>${L().weather_today}: ${esc(ws.condition || "")}</strong>
              <span class="source-badge">${esc(ws.source_label || d.source || "")}</span>
            </div>
            <div class="weather-metrics">
              <span>🌡️ <b>${ws.temp}°C</b> (${ws.temp_min}° / ${ws.temp_max}°)</span>
              <span>💧 ${L().hum_lbl}: <b>${ws.humidity}%</b></span>
              <span>🌧️ ${L().rain_lbl}: <b>${ws.rain} mm</b></span>
              <span>💨 ${L().wind}: <b>${ws.wind_speed} km/h</b></span>
            </div>
          </div>
        ` : ""}

        <p style="margin-top:0.6rem;">${L().watch}: <b>${esc(d.disease)}</b></p>
        <p style="font-size:1.05rem; line-height:1.6; margin:0.6rem 0;">${esc(d.message)}</p>

        <h3 style="margin-top:1rem;">${L().forecast_title}</h3>
        <div class="days">
          ${d.days.map(x => {
            const condIcon = x.condition ? x.condition.split(" ")[0] : "🌤️";
            const safeDate = new Date(x.date + "T00:00:00");
            return `
              <div class="${x.level}" title="${esc(x.condition || '')}">
                <div>${wd.format(safeDate)}</div>
                <small style="font-size:1rem; margin:2px 0;">${condIcon}</small>
                <small><b>${x.temp}°C</b></small>
                <small>${x.temp_min != null ? `${x.temp_min}°/${x.temp_max}°` : ""}</small>
                <small>💧 ${x.humidity}%</small>
                <small>🌧️ ${x.rain}mm</small>
              </div>
            `;
          }).join("")}
        </div>

        ${d.reasons && d.reasons.length ? `
          <h3>${L().why}</h3>
          <ul class="why">${d.reasons.map(r => `<li>${esc(r)}</li>`).join("")}</ul>
        ` : ""}

        <button class="say" onclick="speak(this.dataset.t)" data-t="${esc(readText)}">${L().read}</button>
        <p class="hint" style="margin-top:1.2rem; font-size:0.85rem;">⚠️ ${esc(d.disclaimer)}</p>
      </div>
    `;
  } catch (err) {
    $("risk-out").innerHTML = `<div class="err">${L().net}</div>`;
  }
}

// ---- Render Crop Disease Guide ----
function renderCropGuide() {
  const guideDiv = $("guide-out");
  if (!guideDiv || !window.KB || !window.KB.crops) return;

  const entries = [
    { crop: "wheat", name_hi: "गेहूं (Wheat)", diseases: ["yellow_rust", "brown_rust"] },
    { crop: "mustard", name_hi: "सरसों (Mustard)", diseases: ["white_rust", "powdery_mildew"] },
    { crop: "potato", name_hi: "आलू (Potato)", diseases: ["late_blight", "early_blight"] },
    { crop: "tomato", name_hi: "टमाटर (Tomato)", diseases: ["early_blight", "bacterial_spot", "leaf_curl"] },
    { crop: "cotton", name_hi: "कपास (Cotton)", diseases: ["bacterial_blight"] },
    { crop: "rice", name_hi: "धान (Rice)", diseases: ["blast", "brown_spot"] }
  ];

  guideDiv.innerHTML = `
    <div class="guide-grid">
      ${entries.map(e => `
        <div class="guide-card">
          <h3>🌱 ${lang === "hi" ? e.name_hi : (window.KB.crops[e.crop] ? window.KB.crops[e.crop][lang] : e.crop)}</h3>
          ${e.diseases.map(dk => {
            const dz = window.KB.diseases ? window.KB.diseases[dk] : null;
            if (!dz) return "";
            return `
              <div style="margin: 0.6rem 0; padding: 0.65rem; background: var(--bg); border-radius: 8px;">
                <b style="color: var(--field);">${esc(dz.name[lang])}</b>
                ${dz.category ? `<span class="meta-badge" style="margin-left:0.4rem;">${esc(dz.category[lang])}</span>` : ""}
                <p style="font-size:0.88rem; margin:0.25rem 0;"><b>${L().guide_cause}</b> ${esc(dz[lang].cause)}</p>
                <p style="font-size:0.88rem; margin:0.25rem 0; color:var(--field-dark);"><b>${L().guide_action}</b> ${esc(dz[lang].action)}</p>
                ${dz[lang].fertilizer ? `<p style="font-size:0.86rem; margin:0.25rem 0; color:#7c4a03;"><b>🧪 ${L().guide_fert}</b> ${esc(dz[lang].fertilizer)}</p>` : ""}
              </div>
            `;
          }).join("")}
        </div>
      `).join("")}
    </div>
  `;
}

// ---- Keyboard Listeners ----
$("q").addEventListener("keydown", e => {
  if (e.key === "Enter") sendQ(e.target.value);
});

// Initialize on page load
applyLang();
