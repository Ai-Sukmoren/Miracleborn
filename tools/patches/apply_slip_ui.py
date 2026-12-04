# Adds the "② Paste your slip to confirm" step to the Support screen (index.html and tools/patches/support_admin.js).
import re
slip_html = r'''      <div class="slipbox" id="slipbox">
        <b class="sliph">${th ? '② วางสลิปเพื่อยืนยัน' : '② Paste your slip to confirm'}</b>
        ${!MP.available ? `<p class="hint">${th ? 'การส่งสลิปใช้ได้เมื่อเล่นจากลิงก์เซิร์ฟเวอร์ของเกม' : 'Sending a slip works when you play from the game server link.'}</p>`
        : !ACC.user ? `<p class="hint">${th ? 'เข้าสู่ระบบก่อน เพื่อให้รางวัลเข้าบัญชีของคุณ' : 'Sign in first, so the reward goes to your account.'}</p><button type="button" class="slipbtn" id="slipsignin">${th ? 'เข้าสู่ระบบ / สมัคร' : 'Sign in / Register'}</button>`
        : `<div class="slipdrop" id="slipdrop" tabindex="0" role="button" aria-label="${th ? 'วางหรือเลือกรูปสลิป' : 'Paste or choose your slip image'}">
            <img id="slipprev" alt="" hidden><span id="sliptip">${th ? 'กด Ctrl+V เพื่อวางสลิป หรือแตะเพื่อเลือกรูป' : 'Press Ctrl+V to paste your slip, or tap to choose the image'}</span></div>
          <input type="file" id="slipfile" accept="image/*" hidden>
          <button type="button" class="slipbtn" id="slipsend" disabled>${th ? 'ส่งสลิป' : 'Send slip'}</button>
          <p class="slipres" id="slipres" role="status"></p>`}
      </div>
'''
slip_js = r'''  // ② the slip: paste (Ctrl+V / long-press Paste), drop or choose an image; it is shrunk to a JPEG and checked by the server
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
'''
css = """.supsheet .slipbox { margin-top: 14px; padding: 12px; border: 3px solid #f8c840; background: rgba(5,6,12,.55); display: grid; gap: 10px; }
.supsheet .sliph { color: #f8c840; }
.supsheet .slipdrop { min-height: 110px; display: grid; place-items: center; text-align: center; padding: 10px; border: 3px dashed #4a5ab0; background: #0a1030; cursor: pointer; font-size: 14px; color: #c9d6ff; }
.supsheet .slipdrop.over, .supsheet .slipdrop:focus-visible { border-color: #f8c840; outline: none; }
.supsheet .slipdrop img { max-height: 220px; max-width: 100%; }
.supsheet .slipbtn { padding: 10px 14px; background: #38b848; color: #fff; border: 3px solid #05060c; box-shadow: 3px 3px 0 #05060c; font-family: "Press Start 2P", monospace; font-size: 12px; cursor: pointer; }
.supsheet .slipbtn:disabled { opacity: .45; cursor: default; }
.supsheet .slipres { margin: 0; font-size: 14px; }
.supsheet .slipres small { display: block; margin-top: 6px; color: #b8c4ea; font-size: 13px; }
.supsheet .slipres.good { color: #8cf07a; } .supsheet .slipres.bad { color: #ff9c86; } .supsheet .slipres.wait { color: #f8c840; }
"""
for f in ['index.html', 'tools/patches/support_admin.js']:
    s = open(f, encoding='utf8', newline='').read()
    if 'id="slipbox"' in s:
        print(f, 'already has the slip step'); continue
    m = re.search(r'      <p class="hint" style="margin-top:6px">\$\{th \? `หลังโอน.*?</p>\n', s, re.S)
    assert m, f
    s = s[:m.start()] + slip_html + s[m.end():]
    a = "  update();\n  return p;\n}\n"
    i = s.index('async function supportDialog() {'); j = s.index(a, i)
    s = s[:j] + "  update();\n" + slip_js + "  return p;\n}\n" + s[j + len(a):]
    anchor = '.supsheet .fair { margin-top: 12px;'
    assert s.count(anchor) == 1
    s = s.replace(anchor, css + anchor)
    s = s.replace("<p>${th ? 'สแกนเพื่อสนับสนุน' : 'Scan to donate'}<br>", "<p>${th ? '① สแกนเพื่อจ่าย' : '① Scan to pay'}<br>", 1)
    open(f, 'w', encoding='utf8', newline='').write(s)
    print(f, 'ok')
