# Adds a "Donations" review section to the admin dashboard (index.html and tools/patches/support_admin.js).
for f in ['index.html', 'tools/patches/support_admin.js']:
    s = open(f, encoding='utf8', newline='').read()
    if 'adm-slips' in s:
        print(f, 'already done'); continue
    # 1. load the slips together with the stats
    a = "const load = async () => { try { data = await accApi('admin'); err = ''; } catch (e) { err = e.message; }"
    assert s.count(a) == 1, f
    s = s.replace(a, "const load = async () => { try { data = await accApi('admin'); err = ''; try { slips = await accApi('slips'); } catch {} } catch (e) { err = e.message; }")
    a = "  let data = null, err = '';\n  const ago"
    assert s.count(a) == 1, f
    s = s.replace(a, "  let data = null, err = '', slips = null; const shown = {};\n  const ago")
    # 2. the section, above the accounts table
    a = "    <div class=\"two\"><div><h4>Accounts (${data.accounts.length})</h4>"
    assert s.count(a) == 1, f
    sect = r'''    <h4 class="adm-slips">Donations${slips ? ` · ${slips.pending} waiting` : ''}</h4>
    ${!slips ? '<p class="hint">Loading slips…</p>' : !slips.slips.length ? '<p class="hint">No slips yet.</p>' : `<div class="scroll"><table><thead><tr><th>When</th><th>Player</th><th class="n">Amount</th><th>Status</th><th>What the checker saw</th><th></th></tr></thead><tbody>
      ${slips.slips.map((x) => `<tr class="sl-${x.status}"><td>${ago(x.at)}</td><td>${esc(x.userId || x.name || '?')}</td><td class="n">${x.amount ? x.amount + '฿' : '—'}</td>
        <td><b class="st st-${x.status}">${x.status}</b>${x.decidedBy ? `<br><small>by ${esc(x.decidedBy)}</small>` : ''}</td>
        <td style="white-space:normal;min-width:240px"><small>${x.ai ? `To: ${esc(x.ai.receiver_name || '?')} ${esc(x.ai.receiver_account || '')} · ${esc(x.ai.date || '')} · Ref ${esc((x.qr && x.qr.ref) || x.ai.transaction_ref || '?')}` : esc(x.aiError || '')}${x.reasons && x.reasons.length ? `<br><span style="color:#ff9c86">${x.reasons.map(esc).join('<br>')}</span>` : ''}</small>
          ${shown[x.id] ? `<br><img src="${shown[x.id]}" alt="slip" style="max-width:260px;margin-top:6px;border:2px solid #22305e">` : ''}</td>
        <td style="white-space:normal"><button type="button" class="admbtn" data-slipview="${x.id}">${shown[x.id] ? 'Hide' : 'View'}</button>
          ${x.status === 'pending' ? `<button type="button" class="admbtn ok" data-slipact="approve" data-id="${x.id}">Approve</button><button type="button" class="admbtn no" data-slipact="reject" data-id="${x.id}">Reject</button>` : ''}
          ${x.status === 'approved' ? `<button type="button" class="admbtn no" data-slipact="revoke" data-id="${x.id}">Revoke</button>` : ''}</td></tr>`).join('')}
    </tbody></table></div>`}
'''
    s = s.replace(a, sect + a)
    # 3. clicks: view the slip image, approve / reject / revoke
    a = "  await load();\n  const timer = setInterval("
    assert s.count(a) == 1, f
    s = s.replace(a, r'''  v.addEventListener('click', async (e) => {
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
  const timer = setInterval(''')
    # 4. styles
    a = ".adminsheet .tag { font-size: 11px;"
    assert s.count(a) == 1, f
    s = s.replace(a, """.adminsheet .admbtn { margin: 2px 4px 2px 0; padding: 4px 8px; font-size: 12px; background: #142050; color: #fff4dc; border: 2px solid #4a5ab0; cursor: pointer; }
.adminsheet .admbtn.ok { border-color: #63c74d; } .adminsheet .admbtn.no { border-color: #e43b44; }
.adminsheet .st { font-size: 12px; text-transform: uppercase; } .adminsheet .st-approved { color: #8cf07a; } .adminsheet .st-pending { color: #f8c840; } .adminsheet .st-rejected, .adminsheet .st-revoked { color: #ff9c86; }
.adminsheet tr.sl-pending td { background: rgba(248, 200, 64, .07); }
""" + a)
    open(f, 'w', encoding='utf8', newline='').write(s)
    print(f, 'ok')
