// PromptPay QR payloads (EMVCo / Thai QR): the game's wallet, optionally with a fixed amount.
const PROMPTPAY_ID = '004999004020524'; // the e-wallet ID from the game's PromptPay QR (tag 29, sub-tag 03)
function crc16(s) { let c = 0xffff; for (let i = 0; i < s.length; i++) { c ^= s.charCodeAt(i) << 8; for (let k = 0; k < 8; k++) c = c & 0x8000 ? ((c << 1) ^ 0x1021) & 0xffff : (c << 1) & 0xffff; } return c.toString(16).toUpperCase().padStart(4, '0'); }
function promptpayPayload(amount) {
  const f = (id, v) => id + String(v.length).padStart(2, '0') + v;
  const s = f('00', '01') + f('01', amount ? '12' : '11') + f('29', f('00', 'A000000677010111') + f('03', PROMPTPAY_ID)) + f('53', '764') + (amount ? f('54', (+amount).toFixed(2)) : '') + f('58', 'TH') + '6304';
  return s + crc16(s);
}
if (typeof module !== 'undefined') module.exports = { promptpayPayload, crc16 };
