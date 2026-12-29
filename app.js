(() => {
'use strict';

const $ = id => document.getElementById(id);

const state = {
  pages: [],
  busy: false,
  cancel: false
};

const esc = s => String(s).replace(
  /[&<>"']/g,
  c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  }[c])
);

const rtl = s =>
  (s.match(/[\u0590-\u05ff]/g) || []).length >
  (s.match(/[A-Za-z]/g) || []).length;

const status = s => {
  $('status').textContent = s;
};

// יצירת פסקה עם כיווניות מתאימה
const paragraph = s => {
  const dir = rtl(s) ? 'rtl' : 'ltr';

  return `
    <p dir="${dir}"
       style="text-align:${dir === 'rtl' ? 'right' : 'left'}">
      ${esc(s)}
    </p>
  `;
};

// חילוץ שורות יעיל יותר
function lines(items) {

  const words = items
    .filter(i => i.str && i.str.trim() && i.transform)
    .map(i => ({
      x: i.transform[4],
      y: i.transform[5],
      text: i.str
    }))
    .sort((a, b) => b.y - a.y || a.x - b.x);

  const groups = [];
  let current = null;
