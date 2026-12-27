const TECHNIQUES = [
  { id: "fearmongering", label: "Fearmongering" },
  { id: "scapegoating", label: "Scapegoating" },
  { id: "false_dichotomy", label: "False dichotomy" },
  { id: "decontextualization", label: "Decontextualization" },
  { id: "astroturfing", label: "Astroturfing" },
  { id: "ad_hominem", label: "Ad hominem" },
  { id: "clean", label: "Clean" },
];

const STORE_KEY = "manipulation-detector-daily-v1";

function $(sel, root = document) {
  return root.querySelector(sel);
}

async function loadBank() {
  const res = await fetch("data/bank.json");
  if (!res.ok) throw new Error("Could not load the example bank.");
  return res.json();
}

function liveItems(bank) {
  return bank.items.filter((item) => item.split === "live");
}

function shuffle(list, seed) {
  const arr = list.slice();
  let s = seed >>> 0;
  for (let i = arr.length - 1; i > 0; i -= 1) {
    s = (s * 1664525 + 1013904223) >>> 0;
    const j = s % (i + 1);
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

function todayStamp() {
  const d = new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${y}-${m}-${day}`;
}

function dateSeed(stamp) {
  return stamp.split("-").reduce((acc, part) => acc * 100 + Number(part), 7);
}

function tokenize(text) {
  return text.split(/(\s+)/).filter((part) => part.length);
}

function cueHit(token, cues) {
  const clean = token.replace(/^[^\w]+|[^\w]+$/g, "");
  return cues.some((cue) => cue.toLowerCase().includes(clean.toLowerCase()) && clean.length > 1);
}

function readStore() {
  try {
    return JSON.parse(localStorage.getItem(STORE_KEY) || "{}");
  } catch {
    return {};
  }
}

function writeStore(data) {
  localStorage.setItem(STORE_KEY, JSON.stringify(data));
}

function yesterdayStamp() {
  const d = new Date();
  d.setDate(d.getDate() - 1);
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${y}-${m}-${day}`;
}

function renderChoices(container, onPick) {
  container.innerHTML = "";
  TECHNIQUES.forEach((tech) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = tech.label;
    btn.dataset.tech = tech.id;
    btn.addEventListener("click", () => onPick(tech.id, btn));
    container.appendChild(btn);
  });
}

function setPressed(container, chosen) {
  container.querySelectorAll("button").forEach((btn) => {
    btn.setAttribute("aria-pressed", btn.dataset.tech === chosen ? "true" : "false");
  });
}

function mountPractice() {
  const status = $("#status");
  const textEl = $("#item-text");
  const meta = $("#item-meta");
  const choices = $("#choices");
  const tokens = $("#tokens");
  const feedback = $("#feedback");
  const nextBtn = $("#next");
  let items = [];
  let index = 0;
  let picked = null;
  let wordTapped = false;
  let cueOk = false;
  let answered = false;

  function show() {
    const item = items[index % items.length];
    picked = null;
    wordTapped = false;
    cueOk = false;
    answered = false;
    meta.textContent = `${item.format} · ${item.difficulty} · fictional`;
    textEl.textContent = item.text;
    tokens.innerHTML = "";
    tokenize(item.text).forEach((part) => {
      if (/^\s+$/.test(part)) {
        tokens.appendChild(document.createTextNode(part));
        return;
      }
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "token";
      btn.textContent = part;
      btn.setAttribute("aria-pressed", "false");
      btn.addEventListener("click", () => {
        tokens.querySelectorAll(".token").forEach((el) => el.setAttribute("aria-pressed", "false"));
        btn.setAttribute("aria-pressed", "true");
        wordTapped = true;
        cueOk = cueHit(part, item.cues);
        maybeScore();
      });
      tokens.appendChild(btn);
    });
    renderChoices(choices, (tech) => {
      picked = tech;
      setPressed(choices, tech);
      maybeScore();
    });
    feedback.textContent = item.techniques.includes("clean")
      ? "Pick Clean if nothing is being pushed. Cue tapping is optional on clean items."
      : "Pick a technique, then tap the cue word or phrase.";
    feedback.dataset.state = "";
    nextBtn.hidden = true;
  }

  function maybeScore() {
    if (!picked || answered) return;
    const item = items[index % items.length];
    const isClean = item.techniques.includes("clean");
    if (!isClean && !wordTapped) {
      feedback.textContent = "Technique noted. Now tap the cue word that does the work.";
      return;
    }
    answered = true;
    const techOk = item.techniques.includes(picked);
    const good = techOk && (isClean || cueOk);
    feedback.dataset.state = good ? "good" : "bad";
    const labels = item.techniques.join(", ");
    feedback.textContent = `${good ? "Correct." : "Not quite."} Labeled: ${labels}. ${item.explanation}`;
    nextBtn.hidden = false;
    nextBtn.focus();
  }

  nextBtn.addEventListener("click", () => {
    index += 1;
    show();
  });

  loadBank()
    .then((bank) => {
      items = shuffle(liveItems(bank), Date.now());
      status.textContent = `${items.length} live fictional items. Held-out items stay unseen until weekly rotation.`;
      show();
    })
    .catch((err) => {
      status.textContent = err.message;
    });
}

function mountDaily() {
  const status = $("#status");
  const textEl = $("#item-text");
  const meta = $("#item-meta");
  const choices = $("#choices");
  const tokens = $("#tokens");
  const feedback = $("#feedback");
  const nextBtn = $("#next");
  const streakEl = $("#streak");
  const scoreEl = $("#score");
  const stamp = todayStamp();
  let items = [];
  let index = 0;
  let score = 0;
  let picked = null;
  let wordTapped = false;
  let cueOk = false;
  let answered = false;
  const store = readStore();

  function paintStats() {
    streakEl.textContent = String(store.streak || 0);
    scoreEl.textContent = String(store.lastScore ?? "—");
  }

  function finish() {
    const prev = store.lastDate;
    let streak = store.streak || 0;
    if (prev === stamp) {
      streak = store.streak || 1;
    } else if (prev === yesterdayStamp()) {
      streak += 1;
    } else {
      streak = 1;
    }
    store.lastDate = stamp;
    store.streak = streak;
    store.lastScore = score;
    store.best = Math.max(store.best || 0, score);
    writeStore(store);
    paintStats();
    textEl.textContent = `Drill complete. Score ${score}/5.`;
    meta.textContent = stamp;
    choices.innerHTML = "";
    tokens.innerHTML = "";
    document.querySelectorAll("#main h2, #main .fine").forEach((el) => {
      el.hidden = true;
    });
    feedback.textContent = `Streak: ${streak} day(s). Best today-score saved on this device only.`;
    nextBtn.hidden = true;
  }

  function show() {
    if (index >= items.length) {
      finish();
      return;
    }
    const item = items[index];
    picked = null;
    wordTapped = false;
    cueOk = false;
    answered = false;
    meta.textContent = `Item ${index + 1} of ${items.length} · ${item.format} · fictional`;
    textEl.textContent = item.text;
    tokens.innerHTML = "";
    tokenize(item.text).forEach((part) => {
      if (/^\s+$/.test(part)) {
        tokens.appendChild(document.createTextNode(part));
        return;
      }
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "token";
      btn.textContent = part;
      btn.setAttribute("aria-pressed", "false");
      btn.addEventListener("click", () => {
        tokens.querySelectorAll(".token").forEach((el) => el.setAttribute("aria-pressed", "false"));
        btn.setAttribute("aria-pressed", "true");
        wordTapped = true;
        cueOk = cueHit(part, item.cues);
        maybeScore();
      });
      tokens.appendChild(btn);
    });
    renderChoices(choices, (tech) => {
      picked = tech;
      setPressed(choices, tech);
      maybeScore();
    });
    feedback.textContent = "Pick a technique or Clean, then tap a cue word if one is present.";
    feedback.dataset.state = "";
    nextBtn.hidden = true;
  }

  function maybeScore() {
    if (!picked || answered) return;
    const item = items[index];
    const isClean = item.techniques.includes("clean");
    if (!isClean && !wordTapped) {
      feedback.textContent = "Now tap the cue word.";
      return;
    }
    answered = true;
    const techOk = item.techniques.includes(picked);
    const good = techOk && (isClean || cueOk);
    if (good) score += 1;
    feedback.dataset.state = good ? "good" : "bad";
    feedback.textContent = `${good ? "Correct." : "Not quite."} ${item.explanation}`;
    nextBtn.hidden = false;
    nextBtn.focus();
  }

  nextBtn.addEventListener("click", () => {
    index += 1;
    show();
  });

  paintStats();
  if (store.lastDate === stamp) {
    status.textContent = `You already finished today's drill. Score ${store.lastScore}/5. Streak ${store.streak}.`;
    textEl.textContent = "Come back tomorrow for a new five, or use Practice for more items.";
    meta.textContent = stamp;
    choices.innerHTML = "";
    tokens.innerHTML = "";
    document.querySelectorAll("#main h2, #main .fine").forEach((el) => {
      el.hidden = true;
    });
    nextBtn.hidden = true;
    return;
  }

  loadBank()
    .then((bank) => {
      const pool = liveItems(bank);
      items = shuffle(pool, dateSeed(stamp)).slice(0, 5);
      status.textContent = `Daily drill for ${stamp}. Five fictional items. Scores stay in this browser.`;
      show();
    })
    .catch((err) => {
      status.textContent = err.message;
    });
}

function mountThisWeek() {
  const root = $("#week-list");
  const status = $("#status");
  fetch("data/this-week.json")
    .then((res) => {
      if (!res.ok) throw new Error("No this-week file yet.");
      return res.json();
    })
    .then((data) => {
      status.textContent = `Week ${data.week}. Held-out remaining: ${data.held_out_remaining ?? "—"}.`;
      root.innerHTML = "";
      (data.items || []).forEach((item) => {
        const card = document.createElement("article");
        card.className = "card";
        card.innerHTML = `<p class="kicker">${item.format} · ${item.techniques.join(", ")}</p>
          <p class="item-text"></p>
          <p class="explain"></p>
          <p class="fine">Fictional example.</p>`;
        card.querySelector(".item-text").textContent = item.text;
        card.querySelector(".explain").textContent = item.explanation;
        root.appendChild(card);
      });
    })
    .catch((err) => {
      status.textContent = err.message;
    });
}

document.addEventListener("DOMContentLoaded", () => {
  const page = document.body.dataset.page;
  if (page === "practice") mountPractice();
  if (page === "daily") mountDaily();
  if (page === "this-week") mountThisWeek();
});
