(() => {
  "use strict";

  const $ = id => document.getElementById(id);

  const CONFIG = {
    fastScale: 1.25,
    accurateScale: 2.0,
    maxPixels: 4000000,
    confidenceThreshold: 75,
    minNativeText: 20,
    minOCRText: 15,
    adaptiveRetry: true
  };

  const state = {
    pages: [],
    busy: false,
    cancel: false,
    worker: null,
    workerLanguage: null,
    timings: []
  };

  const now = () => performance.now();

  const elapsed = start =>
    Math.round(performance.now() - start);

  function status(message) {
    $("status").textContent = message;
  }

  function escapeHTML(value) {
    return String(value).replace(
      /[&<>"']/g,
      char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
      }[char])
    );
  }

  function detectDirection(text) {
    const hebrew =
      (text.match(/[\u0590-\u05FF]/g) || []).length;

    const english =
      (text.match(/[A-Za-z]/g) || []).length;

    return hebrew > english ? "rtl" : "ltr";
  }

  function paragraphHTML(text) {
    const direction = detectDirection(text);

    return `<p dir="${direction}" style="text-align:${
      direction === "rtl" ? "right" : "left"
    }">${escapeHTML(text)}</p>`;
  }

  function extractLines(items) {
    const words = items
      .filter(item =>
        item.str &&
        item.str.trim() &&
        item.transform
      )
      .map(item => ({
        x: item.transform[4],
        y: item.transform[5],
        text: item.str
      }))
      .sort((a, b) =>
        b.y - a.y || a.x - b.x
      );

    const groups = [];
    let current = null;

    for (const word of words) {
      if (
        !current ||
        Math.abs(current.y - word.y) >= 5
      ) {
        current = {
          y: word.y,
          words: []
        };

        groups.push(current);
      }

      current.words.push(word);
    }

    return groups
      .map(group =>
        group.words
          .sort((a, b) => a.x - b.x)
          .map(word => word.text)
          .join(" ")
          .trim()
      )
      .filter(Boolean);
  }

  async function resetOCRWorker() {
    if (state.worker) {
      try {
        await state.worker.terminate();
      } catch (error) {
        console.warn(error);
      }
    }

    state.worker = null;
    state.workerLanguage = null;
  }

  async function getOCRWorker(language) {
    if (
      state.worker &&
      state.workerLanguage === language
    ) {
      return {
        worker: state.worker,
        loadTime: 0
      };
    }

  
