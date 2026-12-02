/*
 * تحويل بيانات الدرس إلى HTML.
 * تستخدمه صفحة عرض الدرس وصفحة التحضير (المعاينة المباشرة).
 */
(function () {
  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function totalMinutes(lesson) {
    return (lesson.activities || []).reduce((sum, a) => sum + (Number(a.minutes) || 0), 0);
  }

  function list(items, cls) {
    const clean = (items || []).filter((x) => String(x).trim());
    if (!clean.length) return '<p class="muted">—</p>';
    return `<ul class="${cls || ""}">${clean.map((x) => `<li>${escapeHtml(x)}</li>`).join("")}</ul>`;
  }

  function section(title, body) {
    return `<section class="plan-section"><h3>${escapeHtml(title)}</h3>${body}</section>`;
  }

  function renderActivities(activities) {
    const rows = (activities || []).filter((a) => a.title || a.description);
    if (!rows.length) return '<p class="muted">—</p>';
    return `<ol class="timeline">${rows
      .map(
        (a) => `<li>
          <div class="timeline-head"><strong>${escapeHtml(a.title)}</strong><span class="pill">${escapeHtml(a.minutes || 0)} د</span></div>
          <p>${escapeHtml(a.description)}</p>
        </li>`
      )
      .join("")}</ol>`;
  }

  function renderAssessmentList(questions) {
    const qs = (questions || []).filter((q) => q.question);
    if (!qs.length) return '<p class="muted">—</p>';
    return `<ol class="questions">${qs
      .map(
        (q) => `<li><p>${escapeHtml(q.question)}</p><ul class="options">${(q.options || [])
          .map((o, i) => `<li class="${i === Number(q.answer) ? "correct" : ""}">${escapeHtml(o)}</li>`)
          .join("")}</ul></li>`
      )
      .join("")}</ol>`;
  }

  function renderLessonPlan(lesson) {
    const minutes = totalMinutes(lesson);
    const duration = Number(lesson.duration) || 0;
    const warn = duration && minutes > duration
      ? `<p class="warn">مجموع وقت الأنشطة (${minutes} د) أكثر من مدة الحصة (${duration} د).</p>`
      : "";
    const diff = lesson.differentiation || {};

    return `
      <header class="plan-header">
        <p class="eyebrow">${escapeHtml(lesson.unit || "بدون وحدة")}</p>
        <h2>${escapeHtml(lesson.title || "درس بدون عنوان")}</h2>
        <div class="meta">
          ${lesson.grade ? `<span class="pill">${escapeHtml(lesson.grade)}</span>` : ""}
          <span class="pill">${escapeHtml(duration)} دقيقة</span>
          <span class="pill">${(lesson.objectives || []).length} أهداف</span>
        </div>
      </header>
      ${warn}
      <div class="plan-grid">
        ${section("الأهداف التعليمية", list(lesson.objectives, "checks"))}
        ${section("المفردات", list(lesson.vocabulary, "tags"))}
        ${section("الوسائل والمصادر", list(lesson.resources))}
      </div>
      ${section("التهيئة", `<p>${escapeHtml(lesson.warmup) || '<span class="muted">—</span>'}</p>`)}
      ${section(`الأنشطة (${minutes} د)`, renderActivities(lesson.activities))}
      ${section("التقويم", renderAssessmentList(lesson.assessment))}
      <div class="plan-grid two">
        ${section("دعم الطلاب المحتاجين", `<p>${escapeHtml(diff.support) || "—"}</p>`)}
        ${section("إثراء المتميزين", `<p>${escapeHtml(diff.enrichment) || "—"}</p>`)}
      </div>
      ${section("الواجب", `<p>${escapeHtml(lesson.homework) || "—"}</p>`)}
    `;
  }

  window.LessonRender = { escapeHtml, totalMinutes, renderLessonPlan };
})();
