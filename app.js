(() => {
  "use strict";

  // ==========================================
  // PDF PRECISION v0.8
  // Adaptive OCR | Hebrew + English
  // ==========================================

  const $ = id => document.getElementById(id);

  const CONFIG = {
    fastScale: 1.25,
    accurateScale: 2.0,
    maxPixels: 4000000,

    confidenceThreshold: 78,
    minNativeText: 20,
    minOCRText: 15,

    hebrewPSM: "3",
    englishPSM: "3",

    adaptiveRetry: true,
    showTimings: true
  };

  const state = {
    pages: [],
    busy: false,
    cancel: false,
    worker: null,
    workerLanguage: null,
    timings: [],
    started: 0
  };

  // ==========================================
  // UTILITIES
  // ==========================================

  const now = () => performance.now();

  const elapsed = start =>
    Math.round(performance.now() - start);

  const status = message => {
    $("status").textContent = message;
  };

  const escapeHTML = value =>
    String(value).replace(
      /[&<>"']/g,
      char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
      }[char])
    );

  function detectDirection(text) {
    const hebrew =
      (text.match(/[\u0590-\u05FF]/g) || []).length;

    const english =
      (text.match(/[A-Za-z]/g) || []).length;

    return hebrew > english ? "rtl" : "ltr";
  }

  function paragraphHTML(text) {
    const direction = detectDirection(text);
    const alignment =
      direction === "rtl" ? "right" : "left";

    return `
      <p dir="${direction}"
         style="direction:${direction};
                text-align:${alignment};
                unicode-bidi:plaintext;">
        ${escapeHTML(text)}
      </p>
    `;
  }

  // ==========================================
  // NATIVE PDF TEXT EXTRACTION
  // ==========================================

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

  // ==========================================
  // OCR WORKER MANAGEMENT
  // ==========================================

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

    if (state.worker) {
      await state.worker.terminate();
      state.worker = null;
    }

    const start = now();

    status("טוען מנוע OCR ושפות...");

    const worker = await Tesseract.createWorker(
      language.split("+")
    );

    const psm =
      language === "eng"
        ? CONFIG.englishPSM
        : CONFIG.hebrewPSM;

    await worker.setParameters({
      tessedit_pageseg_mode: psm,
      preserve_interword_spaces: "1"
    });

    state.worker = worker;
    state.workerLanguage = language;

    return {
      worker,
      loadTime: elapsed(start)
    };
  }

  // ==========================================
  // ADAPTIVE IMAGE
