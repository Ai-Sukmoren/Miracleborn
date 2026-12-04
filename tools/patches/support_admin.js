// ---------------------------------------------------------------- Support the game (PromptPay) and the admin dashboard
// Supporter tiers: cosmetic rewards only (shards buy skins; no stats). A small bonus for bigger gifts, capped at Crown Patron.
// Rewards are granted by hand for now: the player sends their transfer slip with their in-game ID.
const SUPPORT_TIERS = [
  { id: 'bronze', baht: 29, shards: 150, color: '#d77643', en: 'Bronze Bell', th: 'ระฆังทองแดง' },
  { id: 'silver', baht: 59, shards: 320, color: '#c0cbdc', en: 'Silver Bell', th: 'ระฆังเงิน' },
  { id: 'gold', baht: 99, shards: 550, color: '#f8c840', en: 'Gold Bell', th: 'ระฆังทอง' },
  { id: 'crown', baht: 199, shards: 1200, color: '#b55088', en: 'Crown Patron', th: 'ผู้อุปถัมภ์มงกุฎ', plus: true },
];
const SUPPORT_QR = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAcoAAAHKAQAAAACr5zZxAAAFYklEQVR42u1dwYrjRhB9JYm1kot9C4EF6ZL8Q8jBnj/JL+QLrIGccthvyI8EZAh7XOaUs3wIDAkEzSGszMp6OXRLljX22NPyyGNPNRhktd50q93VVfWqukcIx7Lw4FwUqlCFXhT0n3Tz9R7EPYDlr0ACAPiYIAVyAH/NNs/9CQBk2v5TrDAimWJe2TtzAvbepgiZekDs3uHMAUYDdWlV3FuFe6vs3apO/1cNndOWFABWMqlrxyRFSBZmItQl0RFWqEIB4EZEpKWO4g+LdwCAv79NAODLjamU1nMGaqSttapGP89KAMDnewBAlWb18ttpVdw7/DxTPNMpodDXDBWrmuZkaS8k0GFS6KuGxq+gw7z5PnlvNJKXxPjKv/0RgDfb0Tcyqz2piKnxrnJM2bYHfWtAsn4ugfGudEoo9AqgzzO5rBAF6NhcQmDMhUAqAFjGAIFVGGW2Un8chSq0FxRk9ogMzDFlIiwxZoY54bNA1CENVV1dI1R6t5oN2+H+/LBrCYCI297VSsYEQPH5ILZyRGBKnYgKVehJ1FW6oS+wId5JknlNvBcApmQFv7mXDuhJBu4BqHJrWdMpcS28ROCuJMtTtRpRRAIAUS0wS5nh1muivhJgZMxBYYGxxq4UqtD+prRYdbUQUEKMmQIUkcgEjFcSImIKK5wLYeUYgIp7qSsX+qZEJ+zFoUijHnG6WOfwxUB9kguZcysPiUsRISXASmIs6okTUbzenuTlONzaYYW+DHQtE6OuhA8iIsIKa5kgohhZW8qsjl09arXQEb5KaPiozu9wx3u1+s4p8d69w/5RBkG4sz5x7jBmT0KXwsoy5aQ19EipE5pIq6PsxUMrv2nPKM6W3kqSidMw/WY/2JOkFOz1JOeeAPfhsBPRRPjKYODpXwJAdWXyulcmq1F+wB6O9yv9cKfbkLnz/rEbpdHyODYptq2M2xyAFEIWYumL5lkTzzpd7Kpwc5FwWmdlVJmPqquXgq688+jXJ5amw1Y4D7S6FBERGTPDlCISAphagUlsimBnC8i8OthhpM7RwfLuKLq12PWixVGtPu6wtwrLE4r68fzwusdsSlygwaFfxzsuuflZUJqa3L3VwgV6m3Ro82e0+tMBi2D/HE6jakRWTwxdN3YlNguwtaPEVrYCxnMepa5i97Vp4g4N3aGBC3QtIjF+UXX1BqO+TWmEY1qn0jYSaRNuTXptIu6GnlJVCsXJEgFcoOXrEDppb3bspFo8zsPY8q44VId135VCn/KaBwss2rZa6T8bdfUg0xTAOgCiWl9FGQB6ftlkC74IQ7B/bToJL+FK3+gcvmahG3oJrxPZa3uwOdWi5UnBZ9EKXlj9ljq+K93fVYYfYTVqrx2aOQrdhka3pdoQFGXDQdjAFitrBeqORegWEM1I6dFhy8CbAtT7rppcJsFaQsDkN/nMTYS5l6gPnPAc916bXLzm4e3hst9+dc1H7HkI01ZZSgIZ2S0gzd1bT+0mhZ4dml22TyciIvaWPfmMzY4SrCU0Ss0zfEd79wjfhBOqUFwded/TvNxxHoxMybsJMCfvIBObEDies+bTI/Lzbu/qXQrkOSQBYjC3xuIkafcxfCv+q85hKI+4L7u1e/IZ8DBp7MEoA7gORsXSsPLAOLfnzAzfYboPkwyv6c7zrio5g0Ilbf3U6yQHkP4B4OukSPAJwHr23+8p8C+8Vn56N5ep3oefmCByBpj8JpsDbxn4y+ERg7O0Wl4iGRj3Co/gLCvi+dbhHSeyw5xgwbbAYBO7yo/PDNRl7e1lGsUDWeHlWQ7E2I76fml9+4HVrJEc2ouk9cA3XKX4jiRT0f+zolCFKvTJ8j+y2fowOSxmFwAAAABJRU5ErkJggg=='; // the PromptPay code (from assets/support-qr.png), built in so it shows wherever the game runs
const ADMIN_IDS = ['icecicle']; // must match ADMINS in server/accounts.js (the server checks it too)
document.head.insertAdjacentHTML('beforeend', `<style>
.supsheet .suphead { text-align: center; margin: 4px 0 12px; }
.supsheet .supgrid { display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 18px; align-items: start; }
.supsheet .tiers { display: grid; gap: 10px; }
.supsheet .tier { display: grid; grid-template-columns: 44px 1fr auto; gap: 12px; align-items: center; padding: 10px 12px; background: #142050; border: 3px solid var(--c); box-shadow: 3px 3px 0 #05060c; }
.supsheet .tier i { width: 44px; height: 44px; background: var(--c); clip-path: polygon(30% 0, 70% 0, 100% 30%, 100% 70%, 70% 100%, 30% 100%, 0 70%, 0 30%); display: grid; place-items: center; font-style: normal; color: #05060c; font-weight: 700; }
.supsheet .tier b { display: block; color: var(--c); }
.supsheet .tier small { color: #dfe6ff; }
#supnote .n, .supsheet .tier .n { font-family: "Press Start 2P", monospace; font-size: 11px; color: #f8c840; }
.adminsheet .tile b, .adminsheet td.n { font-family: "Press Start 2P", monospace; }
.adminsheet td.n { font-size: 11px; }
.supsheet .tier .bt { font-family: "Press Start 2P", monospace; font-size: 14px; color: #fff; white-space: nowrap; text-align: right; }
.supsheet .qr { position: relative; padding: 14px; background: #142050; border: 4px solid #f8c840; box-shadow: 0 0 0 4px #05060c, 6px 6px 0 4px rgba(0,0,0,.55); }
.supsheet .qr::before, .supsheet .qr::after { content: "◆"; position: absolute; top: -13px; color: #f8c840; font-size: 16px; text-shadow: 2px 2px 0 #05060c; }
.supsheet .qr::before { left: 10px; } .supsheet .qr::after { right: 10px; }
.supsheet .qr .code { background: #fff; padding: 8px; border: 3px solid #05060c; box-shadow: inset 0 0 0 2px #c0cbdc; }
.supsheet .qr img { display: block; width: 100%; height: auto; image-rendering: pixelated; }
.supsheet .qr p { margin: 12px 0 0; text-align: center; font-family: "Press Start 2P", monospace; font-size: 11px; line-height: 1.7; color: #f8c840; text-shadow: 2px 2px 0 #05060c; }
.supsheet .qr p span { color: #fff4dc; }
.supsheet button.tier { width: 100%; text-align: left; font: inherit; color: inherit; cursor: pointer; }
.supsheet button.tier[aria-pressed="true"] { background: #24346e; outline: 3px solid #fff4dc; outline-offset: 2px; }
.supsheet button.tier:hover { filter: brightness(1.15); }
.supsheet .otheramt { display: grid; gap: 6px; margin-top: 12px; }
.supsheet .otheramt input { padding: 10px 12px; font-size: 18px; }
.supsheet .qr [hidden] { display: none !important; }
.supsheet .qr canvas { display: block; width: 100%; height: auto; image-rendering: pixelated; }
.supsheet .qr p span { font-size: 15px; }
.supsheet .slipbox { margin-top: 14px; padding: 12px; border: 3px solid #f8c840; background: rgba(5,6,12,.55); display: grid; gap: 10px; }
.supsheet .sliph { color: #f8c840; }
.supsheet .slipdrop { min-height: 110px; display: grid; place-items: center; text-align: center; padding: 10px; border: 3px dashed #4a5ab0; background: #0a1030; cursor: pointer; font-size: 14px; color: #c9d6ff; }
.supsheet .slipdrop.over, .supsheet .slipdrop:focus-visible { border-color: #f8c840; outline: none; }
.supsheet .slipdrop img { max-height: 220px; max-width: 100%; }
.supsheet .slipbtn { padding: 10px 14px; background: #38b848; color: #fff; border: 3px solid #05060c; box-shadow: 3px 3px 0 #05060c; font-family: "Press Start 2P", monospace; font-size: 12px; cursor: pointer; }
.supsheet .slipbtn:disabled { opacity: .45; cursor: default; }
.supsheet .slipres { margin: 0; font-size: 14px; }
.supsheet .slipres small { display: block; margin-top: 6px; color: #b8c4ea; font-size: 13px; }
.supsheet .slipres.good { color: #8cf07a; } .supsheet .slipres.bad { color: #ff9c86; } .supsheet .slipres.wait { color: #f8c840; }
.supsheet .fair { margin-top: 12px; padding: 10px 12px; border: 3px solid #63c74d; background: rgba(5,6,12,.5); }
.supsheet .fair b { color: #8cf07a; }
.supsheet .fair ul { margin: 6px 0 0 18px; padding: 0; }
@media (max-width: 640px) { .supsheet .supgrid { grid-template-columns: 1fr; } .supsheet .qr { max-width: 300px; margin: 0 auto; } }
.adminsheet .tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 10px; margin: 10px 0 14px; }
.adminsheet .tile { padding: 10px 12px; background: #142050; border: 3px solid #2a3a80; box-shadow: 3px 3px 0 #05060c; }
.adminsheet .tile b { display: block; font-family: "Press Start 2P", monospace; font-size: 20px; color: #fff4dc; margin: 6px 0 2px; }
.adminsheet .tile span { font-size: 13px; color: #b8c4ea; }
.adminsheet .tile small { display: block; font-size: 12px; color: #8b9bc8; }
.adminsheet .tile.live { border-color: #63c74d; }
.adminsheet h4 { margin: 14px 0 6px; color: #f8c840; font-family: "Press Start 2P", monospace; font-size: 11px; letter-spacing: .06em; }
.adminsheet .chart { position: relative; display: grid; grid-template-columns: repeat(14, 1fr); gap: 2px; align-items: end; height: 150px; padding: 0 0 0 0; border-bottom: 1px solid #3a4466; }
.adminsheet .chart .grid { position: absolute; left: 0; right: 0; border-top: 1px dashed rgba(139,155,200,.18); pointer-events: none; }
.adminsheet .chart .grid em { position: absolute; right: 100%; top: -8px; padding-right: 6px; font-style: normal; font-size: 11px; color: #8b9bc8; }
.adminsheet .col { position: relative; height: 100%; display: flex; align-items: flex-end; justify-content: center; cursor: default; }
.adminsheet .col .bar { width: 70%; max-width: 26px; min-height: 2px; background: #c08218; border-radius: 4px 4px 0 0; }
.adminsheet .col:hover .bar { background: #d99a2c; }
.adminsheet .col .tip { display: none; position: absolute; bottom: calc(100% + 6px); left: 50%; translate: -50% 0; z-index: 3; white-space: nowrap; padding: 6px 8px; background: #05060c; border: 2px solid #f8c840; font-size: 12px; color: #fff4dc; text-align: left; }
.adminsheet .col:hover .tip, .adminsheet .col.on .tip { display: block; }
.adminsheet .col:first-child .tip, .adminsheet .col:nth-child(-n+8) .tip { left: 0; translate: 0 0; } .adminsheet .col:nth-last-child(-n+4) .tip { left: auto; right: 0; translate: 0 0; }
/* adm-phone: the dashboard on phones */
.modal.adminsheet { max-width: 100vw; overflow-x: clip; }
.adminsheet .two > div, .adminsheet .scroll { min-width: 0; max-width: 100%; }
@media (max-width: 640px) {
  .adminsheet .tiles { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
  .adminsheet .tile b { font-size: 16px; }
  .adminsheet .chartwrap { padding-left: 18px; } .adminsheet .chart { height: 120px; gap: 1px; } .adminsheet .xaxis { gap: 1px; font-size: 10px; }
  .adminsheet .scroll { max-height: none !important; overflow: visible !important; border: 0 !important; }
  .adminsheet table, .adminsheet tbody, .adminsheet tr, .adminsheet td { display: block; width: auto; }
  .adminsheet thead { display: none; }
  .adminsheet tr { display: flex; flex-wrap: wrap; gap: 4px 12px; padding: 10px; margin-bottom: 8px; background: #142050; border: 2px solid #2a3a80; }
  .adminsheet td { border: 0; padding: 0; white-space: normal !important; min-width: 0 !important; text-align: left !important; font-size: 13px; }
  .adminsheet td:first-child { flex-basis: 100%; font-size: 14px; }
  .adminsheet td[data-l]::before { content: attr(data-l) ' '; color: #8b9bc8; font: 500 11px "Pixelify Sans", sans-serif; }
  .adminsheet td.n { font-size: 11px; }
  .adminsheet td.seen, .adminsheet td:last-child { flex-basis: 100%; }
  .adminsheet td.seen img { max-width: 100% !important; }
  .adminsheet .admbtn { padding: 8px 12px; font-size: 13px; }
}

.adminsheet .xaxis { display: grid; grid-template-columns: repeat(14, 1fr); gap: 2px; font-size: 11px; color: #8b9bc8; text-align: center; margin-top: 4px; }
.adminsheet .chartwrap { padding-left: 26px; }
.adminsheet table { width: 100%; border-collapse: collapse; font-size: 13px; }
.adminsheet th, .adminsheet td { padding: 5px 8px; text-align: left; border-bottom: 1px solid #22305e; white-space: nowrap; }
.adminsheet th { color: #b8c4ea; font-weight: 600; }
.adminsheet td.n, .adminsheet th.n { text-align: right; font-variant-numeric: tabular-nums; }
.adminsheet .scroll { max-height: 260px; overflow: auto; border: 2px solid #22305e; }
.adminsheet .two { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); gap: 14px; }
.adminsheet .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: #63c74d; margin-right: 6px; }
.adminsheet .dot.off { background: #3a4466; }
.adminsheet .admbtn { margin: 2px 4px 2px 0; padding: 4px 8px; font-size: 12px; background: #142050; color: #fff4dc; border: 2px solid #4a5ab0; cursor: pointer; }
.adminsheet .admbtn.ok { border-color: #63c74d; } .adminsheet .admbtn.no { border-color: #e43b44; }
.adminsheet .st { font-size: 12px; text-transform: uppercase; } .adminsheet .st-approved { color: #8cf07a; } .adminsheet .st-pending { color: #f8c840; } .adminsheet .st-rejected, .adminsheet .st-revoked { color: #ff9c86; }
.adminsheet tr.sl-pending td { background: rgba(248, 200, 64, .07); }
.adminsheet .tag { font-size: 11px; padding: 1px 6px; border: 1px solid #f8c840; color: #f8c840; margin-left: 4px; }
@media (max-width: 720px) { .adminsheet .two { grid-template-columns: 1fr; } }
</style>`);

// PromptPay QR payloads (EMVCo / Thai QR): the game's wallet, optionally with a fixed amount.
const PROMPTPAY_ID = '004999004020524'; // the e-wallet ID from the game's PromptPay QR (tag 29, sub-tag 03)
function crc16(s) { let c = 0xffff; for (let i = 0; i < s.length; i++) { c ^= s.charCodeAt(i) << 8; for (let k = 0; k < 8; k++) c = c & 0x8000 ? ((c << 1) ^ 0x1021) & 0xffff : (c << 1) & 0xffff; } return c.toString(16).toUpperCase().padStart(4, '0'); }
function promptpayPayload(amount) {
  const f = (id, v) => id + String(v.length).padStart(2, '0') + v;
  const s = f('00', '01') + f('01', amount ? '12' : '11') + f('29', f('00', 'A000000677010111') + f('03', PROMPTPAY_ID)) + f('53', '764') + (amount ? f('54', (+amount).toFixed(2)) : '') + f('58', 'TH') + '6304';
  return s + crc16(s);
}

// the QR library (qrcode-generator, MIT) loads only when the Support screen opens
let qrLib = null;
const loadQrLib = () => (qrLib ||= new Promise((res) => { if (window.qrcode) return res(window.qrcode); const s = document.createElement('script'); s.src = 'https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js'; s.onload = () => res(window.qrcode || null); s.onerror = () => res(null); document.head.appendChild(s); }));
async function drawPromptpay(canvas, amount) {
  const lib = await loadQrLib(); if (!lib) return false;
  const q = lib(0, 'M'); q.addData(promptpayPayload(amount)); q.make();
  const n = q.getModuleCount(), quiet = 3, scale = 8, size = (n + quiet * 2) * scale;
  canvas.width = canvas.height = size; const g = canvas.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, size, size); g.fillStyle = '#05060c';
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (q.isDark(y, x)) g.fillRect((x + quiet) * scale, (y + quiet) * scale, scale, scale);
  return true;
}

async function supportDialog() {
  const th = LANG === 'th';
  let amount = SUPPORT_TIERS[0].baht;
  const tierOf = (a) => [...SUPPORT_TIERS].reverse().find((t) => a >= t.baht) || null;
  const render = () => `<div class="suphead"><h3>${th ? 'สนับสนุนเกม' : 'Support the game'}</h3>
    <p class="hint">${th ? 'เลือกจำนวนเงิน แล้วสแกน QR ยอดเงินจะขึ้นในแอปธนาคารให้เอง' : 'Pick an amount and scan: the QR fills the amount in your banking app for you.'}</p></div>
    <div class="supgrid"><div>
      <div class="tiers">${SUPPORT_TIERS.map((t) => `<button type="button" class="tier" data-amt="${t.baht}" aria-pressed="false" style="--c:${t.color}"><i>${t.id === 'crown' ? '♛' : '★'}</i>
        <div><b>${th ? t.th : t.en}</b><small>${th ? 'เหรียญตรา' : 'Badge'} + <span class="n">${t.shards.toLocaleString()}</span> shards${t.plus ? (th ? ' + ชื่อในเครดิตเกม' : ' + your name in the credits') : ''}</small></div>
        <span class="bt">${t.baht}฿${t.plus ? '+' : ''}</span></button>`).join('')}</div>
      <label class="otheramt">${th ? 'จำนวนอื่น (บาท)' : 'Other amount (baht)'}<input type="number" id="supamt" min="1" max="100000" step="1" inputmode="numeric" placeholder="${th ? 'เช่น 150' : 'e.g. 150'}"></label>
      <div class="fair"><b>${th ? 'ยุติธรรมกับทุกคน' : 'Fair for everyone'}</b><ul>
        <li>${th ? 'Shards ใช้ซื้อสกินเท่านั้น ไม่มีค่าพลัง ไม่มี pay-to-win' : 'Shards only buy cosmetic skins: no stats, no pay-to-win'}</li>
        <li>${th ? 'ทุกสกินเก็บได้ฟรีจากการเล่น' : 'Every skin can also be earned free by playing'}</li>
        <li>${th ? 'ระดับสูงสุดคือผู้อุปถัมภ์มงกุฎ ยอดที่มากกว่านั้นไม่ได้รางวัลเพิ่ม' : 'Crown Patron is the top reward; bigger gifts are welcome but unlock no more'}</li></ul></div>
    </div><div>
      <div class="qr"><div class="code"><canvas id="supqr" width="10" height="10" role="img" aria-label="PromptPay QR code"></canvas><img id="supqrfix" src="${SUPPORT_QR}" alt="PromptPay QR code" width="458" height="458" hidden></div>
        <p>${th ? '① สแกนเพื่อจ่าย' : '① Scan to pay'}<br><span id="supamtlbl"></span></p></div>
      <p class="hint" id="supnote" style="margin-top:10px"></p>
      <div class="slipbox" id="slipbox">
        <b class="sliph">${th ? '② วางสลิปเพื่อยืนยัน' : '② Paste your slip to confirm'}</b>
        ${!MP.available ? `<p class="hint">${th ? 'การส่งสลิปใช้ได้เมื่อเล่นจากลิงก์เซิร์ฟเวอร์ของเกม' : 'Sending a slip works when you play from the game server link.'}</p>`
        : !ACC.user ? `<p class="hint">${th ? 'เข้าสู่ระบบก่อน เพื่อให้รางวัลเข้าบัญชีของคุณ' : 'Sign in first, so the reward goes to your account.'}</p><button type="button" class="slipbtn" id="slipsignin">${th ? 'เข้าสู่ระบบ / สมัคร' : 'Sign in / Register'}</button>`
        : `<div class="slipdrop" id="slipdrop" tabindex="0" role="button" aria-label="${th ? 'วางหรือเลือกรูปสลิป' : 'Paste or choose your slip image'}">
            <img id="slipprev" alt="" hidden><span id="sliptip">${th ? 'กด Ctrl+V เพื่อวางสลิป หรือแตะเพื่อเลือกรูป' : 'Press Ctrl+V to paste your slip, or tap to choose the image'}</span></div>
          <input type="file" id="slipfile" accept="image/*" hidden>
          <button type="button" class="slipbtn" id="slipsend" disabled>${th ? 'ส่งสลิป' : 'Send slip'}</button>
          <p class="slipres" id="slipres" role="status"></p>`}
      </div>
    </div></div>`;
  const p = sheet(th ? 'ผู้สนับสนุน' : 'Supporters', 780, render);
  const v = render.v; v.querySelector('.modal').classList.add('supsheet');
  const update = async () => {
    v.querySelectorAll('.tier').forEach((b) => b.setAttribute('aria-pressed', String(+b.dataset.amt === amount && !v.querySelector('#supamt').value)));
    const t = tierOf(amount);
    v.querySelector('#supamtlbl').textContent = `${amount.toLocaleString()} ฿`;
    v.querySelector('#supnote').innerHTML = t ? (th ? `ได้รับ: <b>${t.th}</b> + <span class="n">${t.shards.toLocaleString()}</span> shards` : `You get: <b>${t.en}</b> + <span class="n">${t.shards.toLocaleString()}</span> shards`) : (th ? 'ขอบคุณมาก! (ระดับแรกเริ่มที่ 29฿)' : 'Thank you! (Rewards start at 29฿)');
    const ok = await drawPromptpay(v.querySelector('#supqr'), amount);
    v.querySelector('#supqr').hidden = !ok; v.querySelector('#supqrfix').hidden = ok;
    if (!ok) v.querySelector('#supamtlbl').textContent = th ? `พิมพ์ยอด ${amount}฿ เองในแอป` : `Type ${amount}฿ in your app`;
  };
  v.querySelectorAll('.tier').forEach((b) => b.addEventListener('click', () => { v.querySelector('#supamt').value = ''; amount = +b.dataset.amt; update(); }));
  v.querySelector('#supamt').addEventListener('input', (e) => { const a = Math.round(+e.target.value); if (a >= 1 && a <= 100000) { amount = a; update(); } });
  update();
  // ② the slip: paste (Ctrl+V / long-press Paste), drop or choose an image; it is shrunk to a JPEG and checked by the server
  let slipData = null;
  const res2 = (html, cls = '') => { const r = v.querySelector('#slipres'); if (r) { r.className = 'slipres ' + cls; r.innerHTML = html; } };
  const takeImage = (file) => {
    if (!file || !/^image\//.test(file.type)) return res2(th ? 'กรุณาวางรูปสลิป' : 'Please paste an image of the slip.', 'bad');
    const img = new Image(); const url = URL.createObjectURL(file);
    img.onload = () => {
      const k = Math.min(1, 1800 / Math.max(img.width, img.height)); const c = document.createElement('canvas');
      c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0, c.width, c.height);
      let q = 0.92; slipData = c.toDataURL('image/jpeg', q);
      while (slipData.length > 2.0e6 && q > 0.5) { q -= 0.1; slipData = c.toDataURL('image/jpeg', q); }
      URL.revokeObjectURL(url);
      const pv = v.querySelector('#slipprev'); pv.src = slipData; pv.hidden = false; v.querySelector('#sliptip').hidden = true;
      v.querySelector('#slipsend').disabled = false; res2(th ? 'พร้อมส่ง กด "ส่งสลิป"' : 'Ready. Press "Send slip".');
    };
    img.onerror = () => res2(th ? 'อ่านรูปนี้ไม่ได้' : 'That image could not be read.', 'bad');
    img.src = url;
  };
  const onPaste = (e) => { if (!document.body.contains(v)) return document.removeEventListener('paste', onPaste); const f = [...(e.clipboardData?.files || [])].find((x) => /^image\//.test(x.type)); if (f) { e.preventDefault(); takeImage(f); } };
  if (v.querySelector('#slipdrop')) {
    document.addEventListener('paste', onPaste);
    const drop = v.querySelector('#slipdrop'), file = v.querySelector('#slipfile');
    drop.addEventListener('click', () => file.click());
    drop.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); file.click(); } });
    drop.addEventListener('dragover', (e) => { e.preventDefault(); drop.classList.add('over'); });
    drop.addEventListener('dragleave', () => drop.classList.remove('over'));
    drop.addEventListener('drop', (e) => { e.preventDefault(); drop.classList.remove('over'); takeImage(e.dataTransfer.files[0]); });
    file.addEventListener('change', () => takeImage(file.files[0]));
    v.querySelector('#slipsend').addEventListener('click', async (e) => {
      if (!slipData) return; const b = e.currentTarget; b.disabled = true;
      res2(th ? 'กำลังตรวจสลิป… (อาจใช้เวลาครึ่งนาที)' : 'Checking your slip… (this can take half a minute)');
      try {
        const r = await accApi('slip', { image: slipData });
        if (r.user) ACC.user = r.user;
        if (r.status === 'approved') { res2(th ? `✅ ยืนยันแล้ว! ${esc(r.tier)} · +${r.shards} shards ขอบคุณที่สนับสนุน!` : `✅ Confirmed! ${esc(r.tier)} · +${r.shards} shards. Thank you for your support!`, 'good'); Bell.win(); slipData = null; }
        else if (r.status === 'pending') { res2((th ? '⏳ ได้รับสลิปแล้ว รอแอดมินตรวจสอบ คุณจะได้รับข้อความเมื่อเสร็จ' : '⏳ Slip received. It is waiting for a quick check by the admin; you will get a message when it is done.') + (r.reasons && r.reasons.length ? `<small>${r.reasons.map(esc).join('<br>')}</small>` : ''), 'wait'); slipData = null; }
        else { res2((th ? '❌ ยืนยันสลิปนี้ไม่ได้' : '❌ This slip could not be confirmed.') + (r.reasons && r.reasons.length ? `<small>${r.reasons.map(esc).join('<br>')}</small>` : ''), 'bad'); b.disabled = false; }
      } catch (err) { res2(`❌ ${esc(err.message)}`, 'bad'); b.disabled = false; }
    });
  }
  v.querySelector('#slipsignin')?.addEventListener('click', async () => { v.querySelector('[data-close]').click(); await signInDialog(); });
  return p;
}

async function adminDialog() {
  let data = null, err = '', slips = null; const shown = {};
  const ago = (t) => { if (!t) return '—'; const s = (Date.now() - t) / 1000; return s < 60 ? 'just now' : s < 3600 ? `${Math.floor(s / 60)} min ago` : s < 86400 ? `${Math.floor(s / 3600)} h ago` : `${Math.floor(s / 86400)} d ago`; };
  const date = (t) => (t ? new Date(t).toLocaleDateString(undefined, { day: 'numeric', month: 'short' }) : '—');
  const tile = (label, v, sub = '', cls = '') => `<div class="tile ${cls}"><span>${label}</span><b>${v}</b>${sub ? `<small>${sub}</small>` : ''}</div>`;
  const render = () => {
    if (!data) return `<h3>Admin dashboard</h3><p class="hint">${err || 'Loading…'}</p>`;
    const T = data.totals, max = Math.max(4, ...data.days.map((d) => d.active)), step = Math.max(1, Math.ceil(max / 4));
    const top = step * 4;
    return `<h3>Admin dashboard</h3><p class="hint">Updated ${new Date(data.at).toLocaleTimeString()} · refreshes every 15 s · activity tracked since ${date(T.trackingSince)}</p>
    <div class="tiles">
      ${tile('Accounts', T.accounts, `+${T.newToday} today · +${T.new7} this week`)}
      ${tile('Online now', T.onlineNow, 'seen in the last 5 min', 'live')}
      ${tile('Active today', T.activeToday)}
      ${tile('Active 7 days', T.active7)}
      ${tile('Active 30 days', T.active30)}
      ${tile('Sign-ins today', T.signInsToday, `${T.signInsTotal} in total`)}
      ${tile('Games played', T.games)}
      ${tile('Live lobbies', data.live ? data.live.lobbies : '—', data.live ? `${data.live.players} players connected` : '')}
    </div>
    <h4>Daily active players · last 14 days</h4>
    <div class="chartwrap"><div class="chart" role="img" aria-label="Daily active players over the last 14 days">
      ${[1, 2, 3, 4].map((k) => `<i class="grid" style="bottom:${(k * step / top) * 100}%"><em>${k * step}</em></i>`).join('')}
      ${data.days.map((d) => `<div class="col"><div class="bar" style="height:${(d.active / top) * 100}%"></div><div class="tip"><b>${date(Date.parse(d.day + 'T12:00:00'))}</b><br>${d.active} active players<br>${d.created} new accounts<br>${d.signIns} sign-ins</div></div>`).join('')}
    </div><div class="xaxis">${data.days.map((d, i) => `<span>${i % 2 === 1 || i === 13 ? new Date(d.day + 'T12:00:00').getDate() : ''}</span>`).join('')}</div></div>
    <h4 class="adm-slips">Donations${slips ? ` · ${slips.pending} waiting` : ''}</h4>
    ${!slips ? '<p class="hint">Loading slips…</p>' : !slips.slips.length ? '<p class="hint">No slips yet.</p>' : `<div class="scroll"><table><thead><tr><th>When</th><th>Player</th><th class="n">Amount</th><th>Status</th><th>What the checker saw</th><th></th></tr></thead><tbody>
      ${slips.slips.map((x) => `<tr class="sl-${x.status}"><td data-l="When">${ago(x.at)}</td><td data-l="Player">${esc(x.userId || x.name || '?')}</td><td class="n" data-l="Amount">${x.amount ? x.amount + '฿' : '—'}</td>
        <td><b class="st st-${x.status}">${x.status}</b>${x.decidedBy ? `<br><small>by ${esc(x.decidedBy)}</small>` : ''}</td>
        <td class="seen" style="white-space:normal;min-width:240px"><small>${x.ai ? `To: ${esc(x.ai.receiver_name || '?')} ${esc(x.ai.receiver_account || '')} · ${esc(x.ai.date || '')} · Ref ${esc((x.qr && x.qr.ref) || x.ai.transaction_ref || '?')}` : esc(x.aiError || '')}${x.reasons && x.reasons.length ? `<br><span style="color:#ff9c86">${x.reasons.map(esc).join('<br>')}</span>` : ''}</small>
          ${shown[x.id] ? `<br><img src="${shown[x.id]}" alt="slip" style="max-width:260px;margin-top:6px;border:2px solid #22305e">` : ''}</td>
        <td style="white-space:normal"><button type="button" class="admbtn" data-slipview="${x.id}">${shown[x.id] ? 'Hide' : 'View'}</button>
          ${x.status === 'pending' ? `<button type="button" class="admbtn ok" data-slipact="approve" data-id="${x.id}">Approve</button><button type="button" class="admbtn no" data-slipact="reject" data-id="${x.id}">Reject</button>` : ''}
          ${x.status === 'approved' ? `<button type="button" class="admbtn no" data-slipact="revoke" data-id="${x.id}">Revoke</button>` : ''}</td></tr>`).join('')}
    </tbody></table></div>`}
    <div class="two"><div><h4>Accounts (${data.accounts.length})</h4><div class="scroll"><table><thead><tr><th>ID</th><th>Name</th><th>Last seen</th><th class="n">Sign-ins</th><th class="n">Games</th><th class="n">Wins</th><th class="n">Shards</th><th>Joined</th></tr></thead><tbody>
      ${data.accounts.map((a) => `<tr><td><span class="dot ${a.lastSeen && Date.now() - a.lastSeen < 5 * 60e3 ? '' : 'off'}"></span>${esc(a.id)}${a.admin ? '<span class="tag">admin</span>' : ''}</td><td data-l="Name">${esc(a.name || '')}</td><td data-l="Seen">${ago(a.lastSeen)}</td><td class="n" data-l="Sign-ins">${a.logins}</td><td class="n" data-l="Games">${a.games}</td><td class="n" data-l="Wins">${a.wins}</td><td class="n" data-l="Shards">${a.shards == null ? '—' : a.shards}</td><td data-l="Joined">${date(a.created)}</td></tr>`).join('')}
    </tbody></table></div></div>
    <div><h4>Recent sign-ins</h4><div class="scroll"><table><thead><tr><th>ID</th><th>When</th></tr></thead><tbody>
      ${data.recent.length ? data.recent.map((r) => `<tr><td>${esc(r.id)}</td><td>${ago(r.at)}</td></tr>`).join('') : '<tr><td colspan="2">No sign-ins recorded yet.</td></tr>'}
    </tbody></table></div></div></div>
    ${err ? `<p class="hint err">${esc(err)}</p>` : ''}`;
  };
  const p = sheet('Admin', 1000, render);
  const v = render.v; v.querySelector('.modal').classList.add('adminsheet');
  const load = async () => { try { data = await accApi('admin'); err = ''; try { slips = await accApi('slips'); } catch {} } catch (e) { err = e.message; } if (document.body.contains(v)) { v.draw(); v.querySelector('.modal').classList.add('adminsheet'); } };
  v.addEventListener('click', async (e) => {
    const col = e.target.closest('.chart .col'); if (col) { const was = col.classList.contains('on'); v.querySelectorAll('.chart .col.on').forEach((c) => c.classList.remove('on')); if (!was) col.classList.add('on'); }
    const vb = e.target.closest('[data-slipview]'), ab = e.target.closest('[data-slipact]');
    if (vb) { const id = vb.dataset.slipview; if (shown[id]) delete shown[id]; else { try { shown[id] = (await accApi('slipimg', { id })).image; } catch (er) { err = er.message; } } v.draw(); v.querySelector('.modal').classList.add('adminsheet'); }
    if (ab) {
      const action = ab.dataset.slipact, id = ab.dataset.id, body = { id, action };
      if (action === 'approve') { const x = slips.slips.find((q) => q.id === id); const a2 = prompt('Amount on the slip (baht)?', x && x.amount ? String(x.amount) : ''); if (!a2) return; body.amount = +a2; }
      if (action === 'reject') { const n = prompt('A short note for the player (optional):', ''); if (n === null) return; body.note = n; }
      if (action === 'revoke' && !confirm('Remove the shards and badge this slip gave?')) return;
      ab.disabled = true; try { await accApi('slipdecide', body); } catch (er) { alert(er.message); } await load();
    }
  });
  await load();
  const timer = setInterval(() => { if (!document.body.contains(v)) return clearInterval(timer); load(); }, 15000);
  return p;
}
