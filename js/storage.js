/*
 * حفظ الدروس اللي يكتبها المعلم في المتصفح (localStorage).
 * كل جهاز ومتصفح له نسخته الخاصة، فاستخدم "تصدير" عشان تاخذ نسخة احتياطية.
 */
(function () {
  const KEY = "digital-ai-lessons:custom";

  function readCustomLessons() {
    try {
      const raw = localStorage.getItem(KEY);
      const list = raw ? JSON.parse(raw) : [];
      return Array.isArray(list) ? list : [];
    } catch (e) {
      return [];
    }
  }

  function writeCustomLessons(list) {
    try {
      localStorage.setItem(KEY, JSON.stringify(list));
      return true;
    } catch (e) {
      return false;
    }
  }

  function saveLesson(lesson) {
    const list = readCustomLessons();
    const i = list.findIndex((l) => l.id === lesson.id);
    if (i >= 0) list[i] = lesson;
    else list.push(lesson);
    return writeCustomLessons(list);
  }

  function deleteLesson(id) {
    return writeCustomLessons(readCustomLessons().filter((l) => l.id !== id));
  }

  function getAllLessons() {
    const builtin = (window.BUILTIN_LESSONS || []).map((l) => ({ ...l, custom: false }));
    const custom = readCustomLessons().map((l) => ({ ...l, custom: true }));
    return builtin.concat(custom);
  }

  function getLessonById(id) {
    return getAllLessons().find((l) => l.id === id) || null;
  }

  function newLessonId() {
    return "lesson-" + Date.now().toString(36);
  }

  window.LessonStore = {
    readCustomLessons,
    writeCustomLessons,
    saveLesson,
    deleteLesson,
    getAllLessons,
    getLessonById,
    newLessonId
  };
})();
