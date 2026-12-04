// Edition settings: change YEAR when a new calendar is released.
const YEAR = 2027;
const REPO = "boraoztunc/bauhaus-calendar";
const RELEASE = `https://github.com/${REPO}/releases/download/v${YEAR}/`;
const MONTHS = ["January", "February", "March", "April", "May", "June", "July",
  "August", "September", "October", "November", "December"];

document.querySelectorAll("[data-year]").forEach((el) => { el.textContent = YEAR; });
document.querySelectorAll("[data-year-next]").forEach((el) => { el.textContent = YEAR + 1; });
document.querySelectorAll("[data-file]").forEach((a) => {
  a.href = RELEASE + a.dataset.file.replace("{Y}", YEAR);
});
document.querySelectorAll("img[data-src]").forEach((img) => {
  img.src = `assets/${YEAR}/${img.dataset.src}.webp`;
});

// ---------- month viewer ----------
const tabs = document.querySelector(".months__tabs");
const img = document.getElementById("month-img");
const nameEl = document.getElementById("month-name");
const list = document.getElementById("month-dates");
let dates = [];

function weekday(m, d) {
  return new Date(Date.UTC(YEAR, m - 1, d)).toLocaleDateString("en-GB", { weekday: "long", timeZone: "UTC" });
}

function show(m, focus = false) {
  tabs.querySelectorAll(".tab").forEach((t, i) => {
    const on = i + 1 === m;
    t.setAttribute("aria-selected", on);
    t.tabIndex = on ? 0 : -1;
    if (on && focus) t.focus();
  });
  const src = `assets/${YEAR}/month-${String(m).padStart(2, "0")}.webp`;
  img.classList.add("is-loading");
  const next = new Image();
  next.onload = () => { img.src = src; img.classList.remove("is-loading"); };
  next.src = src;
  img.alt = `Calendar page for ${MONTHS[m - 1]} ${YEAR}`;
  nameEl.textContent = MONTHS[m - 1];

  const items = dates.filter((e) => e.month === m);
  list.innerHTML = items.length
    ? items.map((e) => `
      <li>
        <span class="n"><span class="dot ${e.kind === "milestone" ? "dot--m" : ""}" aria-hidden="true"></span>${e.day}</span>
        <span><span class="who">${e.name}</span><span class="sub">${e.sub[0].toUpperCase() + e.sub.slice(1)} · ${weekday(m, e.day)} in ${YEAR}</span></span>
      </li>`).join("")
    : `<li><span class="empty">No Bauhaus dates this month.</span></li>`;
}

MONTHS.forEach((name, i) => {
  const b = document.createElement("button");
  b.className = "tab";
  b.type = "button";
  b.role = "tab";
  b.textContent = String(i + 1).padStart(2, "0");
  b.setAttribute("aria-label", name);
  b.addEventListener("click", () => show(i + 1));
  tabs.appendChild(b);
});

const current = () => [...tabs.children].findIndex((t) => t.getAttribute("aria-selected") === "true") + 1;
document.getElementById("month-prev").addEventListener("click", () => show((current() + 10) % 12 + 1));
document.getElementById("month-next").addEventListener("click", () => show(current() % 12 + 1));

tabs.addEventListener("keydown", (e) => {
  const cur = current();
  if (e.key === "ArrowRight") show(cur % 12 + 1, true);
  if (e.key === "ArrowLeft") show((cur + 10) % 12 + 1, true);
});

fetch("data/bauhaus-dates.json")
  .then((r) => r.json())
  .then((d) => { dates = d; show(new Date().getFullYear() === YEAR ? new Date().getMonth() + 1 : 1); })
  .catch(() => show(1));

// ---------- story ----------
const track = document.querySelector(".story__track");
if (track) {
  const slides = [...track.children];
  const now = document.getElementById("story-now");
  const prev = document.getElementById("story-prev");
  const nextBtn = document.getElementById("story-next");
  const smooth = matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
  const index = () => {
    const x = track.scrollLeft;
    return slides.reduce((best, s, i) => Math.abs(s.offsetLeft - x) < Math.abs(slides[best].offsetLeft - x) ? i : best, 0);
  };
  const atEnd = () => track.scrollLeft + track.clientWidth >= track.scrollWidth - 2;
  const update = () => {
    const i = atEnd() ? slides.length - 1 : index();
    now.textContent = String(i + 1).padStart(2, "0");
    prev.disabled = track.scrollLeft <= 2;
    nextBtn.disabled = atEnd();
  };
  const go = (d) => {
    const i = Math.max(0, Math.min(slides.length - 1, index() + d));
    track.scrollTo({ left: slides[i].offsetLeft, behavior: smooth });
  };
  prev.addEventListener("click", () => go(-1));
  nextBtn.addEventListener("click", () => go(1));
  track.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") { e.preventDefault(); go(1); }
    if (e.key === "ArrowLeft") { e.preventDefault(); go(-1); }
  });
  track.addEventListener("scroll", () => requestAnimationFrame(update), { passive: true });
  update();
}
