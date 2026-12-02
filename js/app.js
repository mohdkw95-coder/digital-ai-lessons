/* صفحة مكتبة الدروس: بحث وتصفية حسب الوحدة. */
(function () {
  const { escapeHtml, totalMinutes } = window.LessonRender;
  const lessons = window.LessonStore.getAllLessons();
  const ALL = "الكل";
  let activeUnit = ALL;

  const listEl = document.getElementById("lesson-list");
  const emptyEl = document.getElementById("empty");
  const searchEl = document.getElementById("search");
  const filterEl = document.getElementById("unit-filter");
  const statsEl = document.getElementById("stats");

  function units() {
    return [ALL, ...new Set(lessons.map((l) => l.unit || "بدون وحدة"))];
  }

  function matches(lesson, query) {
    if (!query) return true;
    const haystack = [lesson.title, lesson.unit, ...(lesson.vocabulary || []), ...(lesson.objectives || [])]
      .join(" ")
      .toLowerCase();
    return haystack.includes(query.toLowerCase());
  }

  function renderStats() {
    const custom = lessons.filter((l) => l.custom).length;
    const questions = lessons.reduce((n, l) => n + (l.assessment || []).length, 0);
    statsEl.innerHTML = [
      [lessons.length, "درس"],
      [units().length - 1, "وحدات"],
      [questions, "سؤال تقويم"],
      [custom, "من تحضيرك"]
    ]
      .map(([n, label]) => `<div class="stat"><strong>${n}</strong><span>${label}</span></div>`)
      .join("");
  }

  function renderFilter() {
    filterEl.innerHTML = units()
      .map((u) => `<button type="button" class="chip" aria-pressed="${u === activeUnit}" data-unit="${escapeHtml(u)}">${escapeHtml(u)}</button>`)
      .join("");
  }

  function card(lesson) {
    return `<a class="card" href="lesson.html?id=${encodeURIComponent(lesson.id)}">
      <p class="eyebrow">${escapeHtml(lesson.unit || "بدون وحدة")}${lesson.custom ? ' · <span class="badge">تحضيري</span>' : ""}</p>
      <h2>${escapeHtml(lesson.title)}</h2>
      <p class="muted">${escapeHtml((lesson.objectives || [])[0] || "")}</p>
      <div class="meta">
        <span class="pill">${escapeHtml(lesson.duration)} د</span>
        <span class="pill">${(lesson.activities || []).length} أنشطة · ${totalMinutes(lesson)} د</span>
        <span class="pill">${(lesson.assessment || []).length} أسئلة</span>
      </div>
    </a>`;
  }

  function renderList() {
    const query = searchEl.value.trim();
    const shown = lessons.filter(
      (l) => (activeUnit === ALL || (l.unit || "بدون وحدة") === activeUnit) && matches(l, query)
    );
    listEl.innerHTML = shown.map(card).join("");
    emptyEl.hidden = shown.length > 0;
  }

  filterEl.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-unit]");
    if (!btn) return;
    activeUnit = btn.dataset.unit;
    renderFilter();
    renderList();
  });
  searchEl.addEventListener("input", renderList);

  renderStats();
  renderFilter();
  renderList();
})();
