/* Trip Planner — static client-side version for Neocities */

const DIFFICULTY = {
  easy: "Easy — plenty of seats",
  moderate: "Moderate — book a few months ahead",
  hard: "Hard — limited seats, book early",
  very_hard: "Very hard — may need packages or waitlist",
};

const SUGGESTION_PHRASES = [
  "suggest", "recommend", "ideas", "inspiration", "where should i go", "where to go",
  "places to holiday", "places to visit", "holiday destination", "holiday ideas", "trip ideas",
  "best places", "somewhere to go", "where to travel",
];

const SUGGESTIONS = [
  { name: "Lisbon, Portugal", type: "City break", why: "Sunny, affordable, great food and nightlife.", best_time: "Apr–Oct", budget_hint: "€€", tags: ["food", "beach", "culture"] },
  { name: "Ilulissat, Greenland", type: "Adventure", why: "Icebergs, midnight sun, unique Arctic landscape.", best_time: "Jun–Aug", budget_hint: "€€€€", tags: ["adventure", "remote", "hiking"] },
  { name: "Reykjavik & Iceland", type: "Nature", why: "Waterfalls, hot springs, northern lights.", best_time: "Jun–Aug or Feb–Mar", budget_hint: "€€€", tags: ["adventure", "remote"] },
  { name: "Kyoto, Japan", type: "Culture", why: "Temples, gardens, food markets.", best_time: "Mar–May, Oct–Nov", budget_hint: "€€€", tags: ["culture", "food", "history"] },
  { name: "Patagonia", type: "Adventure", why: "Torres del Paine, glaciers, end-of-the-world hiking.", best_time: "Nov–Mar", budget_hint: "€€€€", tags: ["hiking", "adventure", "remote"] },
  { name: "Longyearbyen, Svalbard", type: "Arctic", why: "Midnight sun, polar bears, dog sledding.", best_time: "Mar–Sep", budget_hint: "€€€€", tags: ["adventure", "remote", "wildlife"] },
  { name: "Barcelona, Spain", type: "City break", why: "Architecture, beaches, tapas.", best_time: "Apr–Oct", budget_hint: "€€", tags: ["food", "beach", "culture"] },
  { name: "Faroe Islands", type: "Remote", why: "Dramatic cliffs, puffins, Nordic villages.", best_time: "Jun–Aug", budget_hint: "€€€", tags: ["adventure", "remote", "hiking"] },
];

const MUST_SEE = {
  greenland: [
    { name: "Ilulissat Icefjord", note: "UNESCO site — boat tours to calving glaciers" },
    { name: "Eqi Glacier", note: "Expedition lodge via boat from Ilulissat" },
    { name: "Arctic Circle Trail", note: "Sisimiut to Kangerlussuaq hike, summer only" },
  ],
  lisbon: [
    { name: "Alfama", note: "Historic neighbourhood, Fado music" },
    { name: "Belém Tower & Pastéis de Belém", note: "Iconic landmarks and custard tarts" },
    { name: "Sintra day trip", note: "Palaces and forests" },
  ],
  svalbard: [
    { name: "Northern lights / midnight sun", note: "Seasonal depending on visit date" },
    { name: "Dog sledding & snowmobile tours", note: "Book via local operators" },
  ],
};

const ILULISSAT_PROFILE = {
  display_name: "Ilulissat, Greenland",
  routes: [
    {
      name: "Via Copenhagen (best overall)", rank: 1,
      why_recommended: "Most reliable schedule and widest date choice. Air Greenland handles the Greenland legs.",
      downsides: "Two layovers; peak summer sells out 4–6 months ahead.",
      total_travel_time: "12–16 h door-to-door",
      typical_cost_eur: "€900–1,600 return",
      reliability: "High — daily CPH–SFJ/GOH in summer",
      legs: [
        { route: "London → Copenhagen (CPH)", hub: "CPH", airlines: ["British Airways", "SAS", "Norwegian", "easyJet"], duration: "1h 50m – 2h 15m", frequency: "10+ daily", difficulty: "easy", booking_url: "https://www.google.com/travel/flights?q=flights+from+{o}+to+Copenhagen", notes: "Allow 2–3 h layover for Air Greenland connection." },
        { route: "Copenhagen (CPH) → Kangerlussuaq (SFJ) or Nuuk (GOH)", hub: "CPH", airlines: ["Air Greenland"], duration: "4h 30m – 5h", frequency: "Daily in summer", difficulty: "hard", booking_url: "https://www.airgreenland.com", notes: "Only Air Greenland flies this route." },
        { route: "SFJ/GOH → Ilulissat (JAV)", hub: "CPH", airlines: ["Air Greenland"], duration: "45m – 1h 15m", frequency: "1–3 daily in summer", difficulty: "moderate", booking_url: "https://www.airgreenland.com", notes: "Book CPH–JAV as one ticket if possible." },
      ],
    },
    {
      name: "Via Reykjavik", rank: 2,
      why_recommended: "Good if you want an Iceland stopover; sometimes cheaper via KEF.",
      downsides: "Air Greenland KEF routes are seasonal and less frequent.",
      total_travel_time: "14–18 h",
      typical_cost_eur: "€850–1,700 return",
      reliability: "Moderate",
      legs: [
        { route: "London → Reykjavik (KEF)", hub: "KEF", airlines: ["Icelandair", "easyJet", "British Airways"], duration: "3h", frequency: "Multiple daily", difficulty: "easy", booking_url: "https://www.google.com/travel/flights?q=flights+from+{o}+to+Reykjavik", notes: "" },
        { route: "Reykjavik → Ilulissat (JAV)", hub: "KEF", airlines: ["Air Greenland"], duration: "3–6 h", frequency: "Seasonal", difficulty: "hard", booking_url: "https://www.airgreenland.com", notes: "Check seasonal schedule; may require overnight in Nuuk." },
      ],
    },
  ],
  hotels: [
    { name: "Hotel Arctic", tier: "upscale", area: "Ilulissat waterfront", why: "Glacier views; base for Icefjord boat tours.", price_hint_eur: "€200–350/night", booking_url: "https://www.booking.com/searchresults.html?ss=Hotel+Arctic+Ilulissat" },
    { name: "Hotel Icefiord", tier: "mid-range", area: "Town centre", why: "Central, good value, near harbour tours.", price_hint_eur: "€120–200/night", booking_url: "https://www.booking.com/searchresults.html?ss=Hotel+Icefiord+Ilulissat" },
    { name: "Hotel Avannaa", tier: "mid-range", area: "Ilulissat", why: "Often available when Hotel Arctic is full.", price_hint_eur: "€100–180/night", booking_url: "https://www.booking.com/searchresults.html?ss=Hotel+Avannaa+Ilulissat" },
  ],
  booking: {
    difficulty: "hard", book_months_ahead: 6,
    summary: "Greenland flights are capacity-limited. Air Greenland is the only airline for Greenland legs.",
    step_by_step: [
      "Search CPH→JAV on airgreenland.com FIRST — try ±3 days if sold out.",
      "Book London→CPH only after Greenland leg is confirmed.",
      "Reserve hotels with free cancellation until flights are ticketed.",
      "Book Icefjord boat tours 2–3 months ahead in summer.",
    ],
    if_flights_full: [
      "Try Kangerlussuaq (SFJ) instead of direct JAV — more seats.",
      "Shift dates by 2–4 days; mid-week often has space.",
      "Book via Visit Greenland packages — they hold block seats.",
      "Call Air Greenland (+299 34 34 34) — waitlists exist.",
      "Consider Reykjavik routing if Copenhagen is sold out.",
    ],
    contact: [
      { name: "Air Greenland", url: "https://www.airgreenland.com", phone: "+299 34 34 34" },
      { name: "Visit Greenland", url: "https://visitgreenland.com", phone: "" },
    ],
  },
};

const LISBON_PROFILE = {
  display_name: "Lisbon, Portugal",
  routes: [{
    name: "Direct flights (recommended)", rank: 1,
    why_recommended: "Many daily non-stops; competitive prices.",
    downsides: "",
    total_travel_time: "2h 45m – 3h",
    typical_cost_eur: "€80–250 return",
    reliability: "Very high",
    legs: [{ route: "London → Lisbon (LIS)", hub: "LIS", airlines: ["TAP", "British Airways", "easyJet", "Ryanair"], duration: "2h 45m", frequency: "15+ daily", difficulty: "easy", booking_url: "https://www.google.com/travel/flights?q=flights+from+{o}+to+Lisbon", notes: "TAP often cheapest; easyJet/Ryanair for budget fares." }],
  }],
  hotels: [
    { name: "Memmo Alfama Hotel", tier: "upscale", area: "Alfama", why: "Boutique with rooftop views.", price_hint_eur: "€150–280/night", booking_url: "https://www.booking.com/searchresults.html?ss=Memmo+Alfama+Lisbon" },
    { name: "Brown's Central Hotel", tier: "mid-range", area: "Baixa", why: "Central; metro and trams nearby.", price_hint_eur: "€100–180/night", booking_url: "https://www.booking.com/searchresults.html?ss=Brown%27s+Central+Lisbon" },
  ],
  booking: {
    difficulty: "easy", book_months_ahead: 2,
    summary: "Standard European route — book 6–8 weeks ahead for best fares.",
    step_by_step: ["Compare Google Flights / Skyscanner.", "Book hotels with free cancellation.", "Alfama/Baixa/Chiado best for sightseeing."],
    if_flights_full: ["Try Gatwick/Stansted for Ryanair/easyJet.", "Fly to Porto and train to Lisbon (~3 h)."],
    contact: [],
  },
};

const PROFILES = {
  ilulissat: ILULISSAT_PROFILE,
  greenland: { ...ILULISSAT_PROFILE, display_name: "Greenland", hotels: [
    { name: "Hotel Hans Egede", tier: "mid-range", area: "Nuuk", why: "Main hotel in capital.", price_hint_eur: "€150–250/night", booking_url: "https://www.booking.com/searchresults.html?ss=Hotel+Hans+Egede+Nuuk" },
    ...ILULISSAT_PROFILE.hotels,
  ]},
  nuuk: { ...ILULISSAT_PROFILE, display_name: "Nuuk, Greenland" },
  lisbon: LISBON_PROFILE,
};

const TO_CPH = {
  oceania: { route: "{origin} → Copenhagen (CPH)", airlines: ["Qatar Airways", "Singapore Airlines", "Emirates", "Qantas"], duration: "22–28 h (1 stop)", frequency: "Daily connections", difficulty: "moderate", booking_url: "https://www.google.com/travel/flights?q=flights+from+{o}+to+Copenhagen", notes: "Connect via Doha, Singapore, or Dubai." },
  north_america: { route: "{origin} → Copenhagen (CPH)", airlines: ["SAS", "United", "Delta", "Lufthansa"], duration: "10–14 h", frequency: "Multiple daily", difficulty: "easy", booking_url: "https://www.google.com/travel/flights?q=flights+from+{o}+to+Copenhagen", notes: "Direct or one-stop via European hub." },
  asia: { route: "{origin} → Copenhagen (CPH)", airlines: ["SAS", "Qatar Airways", "Emirates", "Turkish Airlines"], duration: "14–20 h", frequency: "Daily", difficulty: "moderate", booking_url: "https://www.google.com/travel/flights?q=flights+from+{o}+to+Copenhagen", notes: "" },
  europe: { route: "{origin} → Copenhagen (CPH)", airlines: ["SAS", "Norwegian", "easyJet", "Ryanair"], duration: "1h 30m – 3h", frequency: "Multiple daily", difficulty: "easy", booking_url: "https://www.google.com/travel/flights?q=flights+from+{o}+to+Copenhagen", notes: "Allow 2–3 h layover before Air Greenland." },
};

const TO_KEF = {
  oceania: { route: "{origin} → Reykjavik (KEF)", airlines: ["Qatar Airways", "Finnair"], duration: "24–30 h", frequency: "Daily connections", difficulty: "moderate", booking_url: "https://www.google.com/travel/flights?q=flights+from+{o}+to+Reykjavik", notes: "" },
  europe: { route: "{origin} → Reykjavik (KEF)", airlines: ["Icelandair", "easyJet"], duration: "3h", frequency: "Multiple daily", difficulty: "easy", booking_url: "https://www.google.com/travel/flights?q=flights+from+{o}+to+Reykjavik", notes: "" },
};

const OCEANIA = new Set(["sydney","melbourne","brisbane","perth","adelaide","auckland","wellington","christchurch"]);
const EUROPE = new Set(["london","paris","berlin","amsterdam","dublin","oslo","copenhagen","rome","madrid","barcelona","vienna","zurich","frankfurt","manchester","edinburgh"]);

function enc(s) { return encodeURIComponent(s); }

function regionFor(origin) {
  const k = origin.toLowerCase();
  if ([...OCEANIA].some(c => k.includes(c))) return "oceania";
  if ([...EUROPE].some(c => k.includes(c))) return "europe";
  if (k.includes("york") || k.includes("toronto") || k.includes("chicago") || k.includes("angeles")) return "north_america";
  if (k.includes("tokyo") || k.includes("singapore") || k.includes("dubai") || k.includes("bangkok")) return "asia";
  return "europe";
}

function fillLeg(t, origin) {
  const o = enc(origin);
  return {
    ...t,
    route: t.route.replace("{origin}", origin),
    booking_url: t.booking_url.replace("{o}", o),
    difficulty_label: DIFFICULTY[t.difficulty] || t.difficulty,
  };
}

function adaptRoutes(routes, origin) {
  const reg = regionFor(origin);
  return routes.map(r => {
    const legs = r.legs.map((leg, i) => {
      if (i !== 0) return { ...leg, booking_url: leg.booking_url.replace("{o}", enc(origin)), difficulty_label: DIFFICULTY[leg.difficulty] };
      const hub = leg.hub || "CPH";
      const templates = hub === "KEF" ? TO_KEF : TO_CPH;
      const t = templates[reg] || templates.europe;
      if (reg !== "europe" || leg.route.includes("London")) {
        return fillLeg(t, origin);
      }
      return { ...leg, route: leg.route.replace(/London/g, origin), booking_url: leg.booking_url.replace(/London/g, enc(origin)), difficulty_label: DIFFICULTY[leg.difficulty] };
    });
    let why = r.why_recommended.replace(/London connections/g, `connections from ${origin}`);
    let time = r.total_travel_time;
    let cost = r.typical_cost_eur;
    if (reg === "oceania" && time.includes("12–16")) time = "28–36 h door-to-door";
    if (reg === "oceania" && cost.includes("900")) cost = "A$2,500–4,500 / €1,400–2,200 return";
    return { ...r, legs, why_recommended: why, total_travel_time: time, typical_cost_eur: cost };
  });
}

function resolveProfile(dest) {
  const key = dest.toLowerCase();
  for (const [k, p] of Object.entries(PROFILES)) {
    if (key.includes(k)) return JSON.parse(JSON.stringify(p));
  }
  return null;
}

function getRecommendations(origin, destination) {
  const profile = resolveProfile(destination);
  if (profile) {
    return {
      display_name: profile.display_name,
      routes: adaptRoutes(profile.routes, origin),
      hotels: profile.hotels,
      booking: profile.booking,
      must_see: MUST_SEE[Object.keys(MUST_SEE).find(k => destination.toLowerCase().includes(k))] || [],
    };
  }
  const o = enc(origin), d = enc(destination);
  return {
    display_name: destination,
    routes: [{ name: "Search flights", rank: 1, why_recommended: "Compare non-stop and one-stop options.", downsides: "", total_travel_time: "Varies", typical_cost_eur: "Compare on Google Flights", reliability: "Varies",
      legs: [{ route: `${origin} → ${destination}`, airlines: ["Check Google Flights"], duration: "—", frequency: "—", difficulty: "easy", difficulty_label: DIFFICULTY.easy, booking_url: `https://www.google.com/travel/flights?q=flights+from+${o}+to+${d}`, notes: "" }] }],
    hotels: [{ name: "Search hotels", tier: "mid-range", area: destination, why: "Sort Booking.com by review score.", price_hint_eur: "Varies", booking_url: `https://www.booking.com/searchresults.html?ss=${d}` }],
    booking: { difficulty: "moderate", difficulty_label: DIFFICULTY.moderate, book_months_ahead: 2, summary: "Book 6–8 weeks ahead for best fares.", step_by_step: ["Compare Google Flights, Skyscanner, Kayak."], if_flights_full: ["Try ±2 days.", "Check nearby airports."], contact: [] },
    must_see: [],
  };
}

function buildLinks(origin, dest, depart, ret, checkIn, checkOut) {
  const o = enc(origin), d = enc(dest);
  return [
    { label: "Google Flights", url: `https://www.google.com/travel/flights?q=flights+from+${o}+to+${d}+on+${depart}` },
    { label: "Skyscanner", url: `https://www.skyscanner.net/transport/flights/${o}/${d}/` },
    { label: "Booking.com", url: `https://www.booking.com/searchresults.html?ss=${d}&checkin=${checkIn}&checkout=${checkOut}` },
    { label: "Rome2Rio", url: `https://www.rome2rio.com/map/${o}/${d}` },
  ];
}

const MONTHS = { january:1,jan:1,february:2,feb:2,march:3,mar:3,april:4,apr:4,may:5,june:6,jun:6,july:7,jul:7,august:8,aug:8,september:9,sep:9,sept:9,october:10,oct:10,november:11,nov:11,december:12,dec:12 };

function parseQuery(text) {
  const q = text.trim();
  const lower = q.toLowerCase();
  const intent = { origin: null, destination: null, nights: 7, budget_eur: null, interests: null, wants_suggestions: SUGGESTION_PHRASES.some(p => lower.includes(p)) };

  for (const pat of [/\bfrom\s+([A-Za-z][A-Za-z\s,\-]{1,40}?)(?:\s+(?:to|in|for|on|\d)|$|,)/i, /\bleaving\s+([A-Za-z][A-Za-z\s,\-]{1,40}?)(?:\s+(?:to|for|on|\d)|$|,)/i, /(?:^|\b)([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)\s+to\s+/]) {
    const m = q.match(pat);
    if (m) {
      const c = m[1].trim().replace(/[,\\.]$/, "");
      if (!["a","the","plan","trip","suggest","find"].includes(c.toLowerCase())) { intent.origin = c; break; }
    }
  }

  const MONTH_NAMES = new Set(Object.keys(MONTHS));

  if (!intent.wants_suggestions || /\b(?:trip|fly|plan|go)\s+to\s+[A-Za-z]/i.test(q) || /\bin\s+[A-Za-z]/i.test(q)) {
    for (const pat of [
      /\b(?:[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?\s+)?to\s+([A-Za-z][A-Za-z\s,\-]{1,50}?)(?:\s+(?:in|for|from|on|\d)|$|,|\?)/i,
      /\btrip\s+to\s+([A-Za-z][A-Za-z\s,\-]{1,50})/i,
      /\bvisiting\s+([A-Za-z][A-Za-z\s,\-]{1,40})/i,
      /\bin\s+([A-Za-z][A-Za-z\s,\-]{1,40}?)(?:\s+(?:for|from|on|in|\d)|$|,)/i,
    ]) {
      const m = q.match(pat);
      if (m) {
        let dest = m[1].trim().replace(/[,\\.?]$/, "");
        if (MONTH_NAMES.has(dest.toLowerCase())) continue;
        if (!["the","a","holiday","holidays","go","visit"].includes(dest.toLowerCase())) {
          intent.destination = dest;
          intent.wants_suggestions = false;
          break;
        }
      }
    }
  }

  const dm = lower.match(/(\d+)\s*[- ]?day/);
  if (dm) intent.nights = Math.max(parseInt(dm[1]) - 1, 1);
  else if (/week/.test(lower)) intent.nights = 7;

  for (const kw of ["hiking","food","history","wildlife","beach","art"]) {
    if (lower.includes(kw)) { intent.interests = kw; break; }
  }

  const today = new Date();
  let depart = new Date(today.getTime() + 42 * 86400000);
  for (const [name, num] of Object.entries(MONTHS)) {
    if (new RegExp(`\\b${name}\\b`).test(lower)) {
      let y = today.getFullYear();
      if (num < today.getMonth() + 1) y++;
      depart = new Date(y, num - 1, 15);
      break;
    }
  }
  intent.depart = depart.toISOString().slice(0, 10);
  const ret = new Date(depart.getTime() + intent.nights * 86400000);
  intent.return_date = ret.toISOString().slice(0, 10);

  return intent;
}

function plan(query) {
  const intent = parseQuery(query);

  if (intent.wants_suggestions && !intent.destination) {
    let pool = SUGGESTIONS;
    if (intent.interests) pool = SUGGESTIONS.filter(s => s.tags.includes(intent.interests));
    return { mode: "suggestions", suggestions: pool.slice(0, 8), note: "Pick a destination, then ask again with your departure city — e.g. \"Plan a week in Lisbon from Sydney\"." };
  }

  if (!intent.destination) {
    return { mode: "error", error: "Please mention where you want to go, or ask me to suggest holiday destinations." };
  }

  if (!intent.origin) {
    return { mode: "error", error: 'Please mention departure city (e.g. "Plan a week in Lisbon from Sydney").' };
  }

  const guide = getRecommendations(intent.origin, intent.destination);
  return {
    mode: "plan",
    origin: intent.origin,
    destination: guide.display_name,
    dates: `${intent.depart} → ${intent.return_date}`,
    nights: intent.nights,
    recommended_route: guide.routes[0] || null,
    alternative_routes: guide.routes.slice(1),
    booking: guide.booking,
    hotels: guide.hotels,
    must_see: guide.must_see,
    compare_links: buildLinks(intent.origin, intent.destination, intent.depart, intent.return_date, intent.depart, intent.return_date),
  };
}

function esc(s) {
  return String(s ?? "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
}

function badgeClass(d) {
  if (d === "easy") return "badge-easy";
  if (d === "moderate") return "badge-moderate";
  return "badge-hard";
}

function renderPlan(plan) {
  if (plan.mode === "error" || plan.error) return `<div class="card error"><h2>Missing information</h2><p>${esc(plan.error)}</p></div>`;
  if (plan.mode === "suggestions") {
    let h = `<div class="plan"><div class="card"><h2>Holiday ideas</h2><p class="meta">${esc(plan.note)}</p>`;
    plan.suggestions.forEach(s => {
      h += `<div class="suggestion"><strong>${esc(s.name)}</strong> <span class="meta">(${esc(s.type)} · ${esc(s.budget_hint)})</span>`;
      h += `<div class="meta">${esc(s.why)}</div><div class="meta">Best time: ${esc(s.best_time)}</div></div>`;
    });
    return h + `</div></div>`;
  }

  let html = `<div class="plan"><div class="card"><h2>${esc(plan.origin)} → ${esc(plan.destination)}</h2>`;
  html += `<div class="meta">${esc(plan.dates)} · ${plan.nights} nights</div></div>`;

  const route = plan.recommended_route;
  if (route) {
    html += `<div class="card"><h2>Best route: ${esc(route.name)}</h2><p>${esc(route.why_recommended)}</p>`;
    html += `<div class="meta">${esc(route.total_travel_time)} · ${esc(route.typical_cost_eur)} · ${esc(route.reliability)}</div>`;
    route.legs.forEach((leg, i) => {
      html += `<div class="leg"><div class="leg-title">Leg ${i+1}: ${esc(leg.route)}</div>`;
      html += `<div class="leg-airlines"><strong>Fly with:</strong> ${esc(leg.airlines.join(", "))}</div>`;
      html += `<div class="leg-detail">${esc(leg.duration)} · ${esc(leg.frequency)} · <span class="badge ${badgeClass(leg.difficulty)}">${esc(leg.difficulty_label || DIFFICULTY[leg.difficulty])}</span></div>`;
      if (leg.notes) html += `<div class="leg-detail">${esc(leg.notes)}</div>`;
      if (leg.booking_url) html += `<a class="btn" href="${esc(leg.booking_url)}" target="_blank" rel="noopener">Book this leg</a>`;
      html += `</div>`;
    });
    html += `</div>`;
  }

  const b = plan.booking;
  if (b) {
    html += `<div class="card"><h2>How to get booked <span class="badge ${badgeClass(b.difficulty)}">${esc(b.difficulty_label || DIFFICULTY[b.difficulty])}</span></h2>`;
    html += `<p>${esc(b.summary)}</p><h3>Step-by-step</h3><ul class="tips">${b.step_by_step.map(s => `<li>${esc(s.replace(/^\\d+\\.\\s*/, ""))}</li>`).join("")}</ul>`;
    if (b.if_flights_full?.length) html += `<h3>If flights are full</h3><ul class="tips">${b.if_flights_full.map(s => `<li>${esc(s)}</li>`).join("")}</ul>`;
    if (b.contact?.length) html += `<div class="links-row">${b.contact.map(c => `<a class="link-chip" href="${esc(c.url)}" target="_blank">${esc(c.name)}</a>`).join("")}</div>`;
    html += `</div>`;
  }

  if (plan.hotels?.length) {
    html += `<div class="card"><h2>Where to stay</h2>`;
    plan.hotels.forEach(hotel => {
      html += `<div class="hotel"><strong>${esc(hotel.name)}</strong> <span class="meta">(${esc(hotel.tier)}, ${esc(hotel.area)}) · ${esc(hotel.price_hint_eur)}</span>`;
      html += `<div class="meta">${esc(hotel.why)}</div><a class="btn" href="${esc(hotel.booking_url)}" target="_blank" rel="noopener">Check availability</a></div>`;
    });
    html += `</div>`;
  }

  if (plan.must_see?.length) {
    html += `<div class="card"><h2>Must-see</h2><ul class="tips">${plan.must_see.map(p => `<li><strong>${esc(p.name)}</strong> — ${esc(p.note)}</li>`).join("")}</ul></div>`;
  }

  if (plan.compare_links?.length) {
    html += `<div class="card"><h2>Compare prices</h2><div class="links-row">${plan.compare_links.map(l => `<a class="link-chip" href="${esc(l.url)}" target="_blank">${esc(l.label)}</a>`).join("")}</div></div>`;
  }

  return html + `</div>`;
}

// --- UI ---
const chat = document.getElementById("chat");
const input = document.getElementById("input");
const send = document.getElementById("send");
const starters = document.getElementById("starters");

function appendUser(text) {
  const el = document.createElement("div");
  el.className = "message user";
  el.textContent = text;
  chat.appendChild(el);
  chat.scrollTop = chat.scrollHeight;
}

function appendPlan(plan) {
  const wrap = document.createElement("div");
  wrap.innerHTML = renderPlan(plan);
  chat.appendChild(wrap);
  chat.scrollTop = chat.scrollHeight;
}

function sendMessage(text) {
  if (!text.trim()) return;
  starters.style.display = "none";
  appendUser(text.trim());
  appendPlan(plan(text.trim()));
  input.value = "";
  input.focus();
}

send.addEventListener("click", () => sendMessage(input.value));
input.addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(input.value); } });
starters.addEventListener("click", e => { const b = e.target.closest(".starter"); if (b?.dataset.prompt) sendMessage(b.dataset.prompt); });
input.focus();
