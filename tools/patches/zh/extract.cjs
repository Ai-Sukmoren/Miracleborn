// Extracts every user-facing English text chunk from Miracleborn's index.html.
// node extract.cjs <index.html> <out.json>
const fs = require('fs');
const acorn = require('acorn');
const walk = require('acorn-walk');
const [, , SRC, OUT] = process.argv;
const html = fs.readFileSync(SRC, 'utf8');

const THAI = /[฀-๿]/;
const PH = '\u0001';
const chunks = new Map(); // text -> {n, line, ctx}

function lineOf(pos) { let n = 1; for (let i = 0; i < pos; i++) if (html.charCodeAt(i) === 10) n++; return n; }
const lineCache = []; { let p = 0; lineCache.push(0); while ((p = html.indexOf('\n', p)) >= 0) { p++; lineCache.push(p); } }
function line(pos) { let lo = 0, hi = lineCache.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (lineCache[m] <= pos) lo = m; else hi = m - 1; } return lo + 1; }

const ENT = { '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'", '&nbsp;': ' ', '&times;': '×', '&middot;': '·', '&hellip;': '…', '&rarr;': '→', '&larr;': '←', '&mdash;': '—', '&ndash;': '–' };
const decode = (s) => s.replace(/&[a-z#0-9]+;/gi, (m) => ENT[m] ?? m);

function looksLikeText(s, prose) {
  if (!/[A-Za-z]{2,}/.test(s)) return false;
  if (THAI.test(s)) return false;
  const plain = s.replace(/\{\d+\}/g, '').trim();
  if (!/[A-Za-z]{2,}/.test(plain)) return false;
  if (/^(https?:|data:|mb-|#[0-9a-f]{3,8}$|rgba?\(|var\(|url\()/i.test(plain)) return false;
  if (/[{}]|=>|\d(px|em|ms|vw|vh|deg)\b|^\.[a-z]|^--|^\/|^[\w-]+:\s*[^;]+;/.test(plain)) return false;
  if (/^[a-z0-9_\-.:#\[\]=,> *()'"%+]+$/.test(plain) && !(prose && /^[a-z ,.'’()!?:;…-]+$/.test(plain) && (/ /.test(plain.trim()) || /^(or|and|to|the|for|from|in|at|of|with|by|on|is|are|has|have|attacks|defends|then|you|your|skill|left|each|per|a|an)$/.test(plain.replace(/[^a-z]/g, ''))))) return false; // lower-case code-ish tokens, selectors, css values
  if (/^[a-z]+[A-Z]\w*$/.test(plain)) return false; // camelCase id
  if (/^[A-Z0-9_]{6,}$/.test(plain) && !/ /.test(plain)) return false; // CONSTANT_NAMES
  if (/^[MLCQZHVmlcqzhv][\d\s.,\-MLCQZHVmlcqzhvAaSsTt]+$/.test(plain)) return false; // svg path
  return true;
}

function add(text, pos, ctx, prose) {
  let t = decode(text).replace(/\s+/g, ' ').trim();
  if (!t || t.length > 1500) return;
  // renumber placeholders
  let k = 0; t = t.split(PH).reduce((a, part, i) => (i ? a + '{' + (k++) + '}' + part : part), '');
  t = t.replace(/^(\{\d+\})+\s*$/, '');
  if (!looksLikeText(t, prose)) return;
  const e = chunks.get(t);
  if (e) e.n++; else chunks.set(t, { n: 1, line: line(pos), ctx });
}

function addJoined(joined, pos, ctx) {
  if (!/[A-Za-z]{2,}/.test(joined)) return;
  if (joined.includes('<')) {
    // attributes that show text
    for (const m of joined.matchAll(/\b(?:title|data-tip|placeholder|aria-label|alt|data-label|data-name)="([^"]*)"/g)) add(m[1], pos, ctx + ':attr');
    const noStyle = joined.replace(/<style[\s\S]*?<\/style>/gi, '<x>').replace(/<svg[\s\S]*?<\/svg>/gi, '<x>');
    for (const piece of noStyle.split(/<[^>]*>|<[^>]*$|^[^<]*>/)) add(piece, pos, ctx, true);
  } else add(joined, pos, ctx, joined.includes(PH) && / /.test(joined));
}

const HTMLISH = /html|Html|ico\w*\(|avatar|Svg|svg|bar\(|sprite|chip\(|badge|img\(|portrait|card\(|star/;
function flatten(node, src) {
  if (node.type === 'Literal' && typeof node.value === 'string') return [node.value];
  if (node.type === 'TemplateLiteral') {
    const out = [];
    node.quasis.forEach((q, i) => {
      out.push(q.value.cooked ?? q.value.raw);
      if (i < node.expressions.length) {
        const ex = node.expressions[i]; const s = src.slice(ex.start, ex.end);
        out.push(HTMLISH.test(s) && !/^esc\(/.test(s) ? '<x>' : PH);
      }
    });
    return [out.join('')];
  }
  if (node.type === 'BinaryExpression' && node.operator === '+') return [flatten(node.left, src).join('') + flatten(node.right, src).join('')];
  return [PH];
}
const stringy = (n) => (n.type === 'Literal' && typeof n.value === 'string') || n.type === 'TemplateLiteral' || (n.type === 'BinaryExpression' && n.operator === '+' && (stringy(n.left) || stringy(n.right)));

const SKIP_CALLS = /^(querySelector|querySelectorAll|getElementById|addEventListener|removeEventListener|closest|matches|getItem|setItem|removeItem|add|remove|toggle|contains|setAttribute|getAttribute|removeAttribute|createElement|createElementNS|getContext|startsWith|endsWith|includes|indexOf|split|join|replace|replaceAll|test|match|padStart|padEnd|setProperty|getPropertyValue|insertAdjacentHTML|fetch|play|sfx|tone|dispatchEvent|CustomEvent|RegExp|Function|require|bootAt|observe|animate|has|get|set|delete|send|emit|on|off|register|postMessage|open|assign|key|encodeURIComponent|decodeURIComponent|parseInt|parseFloat|Number|String|Symbol|createObjectURL|getElementsByClassName|getElementsByTagName|vfx|fx|spawn|anim|setAnim|load|drawImage|toDataURL|toLocaleString|localeCompare|trTree)$/;

const ID_SKIP = /^(fetch|require|bootAt|sfx|tone|mgTone|parseInt|parseFloat|Number|String|Symbol|RegExp|Function|setLang|vfx|fx|el|qs|qsa|\$|\$\$|api|post|getJSON)$/;
function scan(code, offset) {
  let ast;
  try { ast = acorn.parse(code, { ecmaVersion: 'latest', sourceType: 'script', allowReturnOutsideFunction: true, allowHashBang: true }); } catch (e) { console.error('parse fail at', line(offset), e.message); return; }
  walk.ancestor(ast, {
    Literal(n, anc) { if (typeof n.value === 'string') visit(n, anc); },
    TemplateLiteral(n, anc) { visit(n, anc); },
    BinaryExpression(n, anc) { if (n.operator === '+' && stringy(n)) visit(n, anc); },
  });
  function visit(n, anc) {
    const parent = anc[anc.length - 2];
    if (!parent) return;
    if (parent.type === 'BinaryExpression' && parent.operator === '+' && stringy(parent)) return; // the chain's top handles it
    if (parent.type === 'BinaryExpression' && /^[=!<>]/.test(parent.operator)) return;
    if (parent.type === 'Property' && parent.key === n && !parent.computed) return;
    if (parent.type === 'MemberExpression' && parent.property === n) return;
    if (parent.type === 'SwitchCase' || parent.type === 'ImportDeclaration' || parent.type === 'TaggedTemplateExpression') return;
    if (parent.type === 'UnaryExpression') return;
    let ctx = parent.type;
    if (parent.type === 'CallExpression' || parent.type === 'NewExpression') {
      const c = parent.callee; const name = c.type === 'Identifier' ? c.name : c.type === 'MemberExpression' && c.property.type === 'Identifier' ? c.property.name : '';
      if (parent.arguments.includes(n)) {
        if (c.type === 'MemberExpression' ? SKIP_CALLS.test(name) : ID_SKIP.test(name)) return;
        ctx = 'call:' + name;
      }
    } else if (parent.type === 'Property') ctx = 'prop:' + (parent.key.name || parent.key.value);
    else if (parent.type === 'AssignmentExpression') { const l = parent.left; ctx = 'assign:' + (l.type === 'MemberExpression' && l.property.name ? l.property.name : l.name || ''); if (/^(className|id|type|src|href|cssText|display|background|color|width|height|font|fillStyle|strokeStyle|textAlign|textBaseline|position|transform|filter|opacity|animation|value|key|kind|mode|state|phase|anim|dir|lineCap|lineJoin|globalCompositeOperation)$/.test(ctx.slice(7))) return; }
    else if (parent.type === 'VariableDeclarator') ctx = 'var:' + (parent.id.name || '');
    const joined = flatten(n, code).join('');
    addJoined(joined, offset + n.start, ctx);
  }
}

if (/\.js$/.test(SRC)) { scan(html, 0); const list = [...chunks.entries()].map(([text, v]) => ({ text, ...v })).sort((a, b) => a.line - b.line); fs.writeFileSync(OUT, JSON.stringify(list)); console.log('chunks', list.length); process.exit(0); }
// inline scripts
const re = /<script(\s[^>]*)?>([\s\S]*?)<\/script>/g; let m;
while ((m = re.exec(html))) {
  const attrs = m[1] || ''; const code = m[2];
  if (/\bsrc=/.test(attrs) || !code.trim()) continue;
  /* art blobs are parsed too; long literals are ignored in add() */
  scan(code, m.index + m[0].indexOf('>') + 1);
}
// static body html (outside scripts / styles)
{
  let body = html.slice(html.indexOf('<body'));
  body = body.replace(/<script[\s\S]*?<\/script>/g, (s) => ' '.repeat(0) + '<x>').replace(/<style[\s\S]*?<\/style>/g, '<x>');
  addJoined(body, html.indexOf('<body'), 'static');
}
const list = [...chunks.entries()].map(([text, v]) => ({ text, ...v })).sort((a, b) => a.line - b.line);
fs.writeFileSync(OUT, JSON.stringify(list, null, 0).replace(/\},\{/g, '},\n{'));
console.log('chunks', list.length, 'chars', list.reduce((a, c) => a + c.text.length, 0), 'with placeholders', list.filter((c) => /\{\d+\}/.test(c.text)).length);
