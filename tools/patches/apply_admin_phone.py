# Admin dashboard on phones: tables become labelled cards (nothing cut off), the dashboard never grows wider than
# the screen, and tapping a chart bar shows that day's numbers (hover doesn't exist on touch screens).
for f in ['index.html', 'tools/patches/support_admin.js']:
    s = open(f, encoding='utf8', newline='').read()
    if 'adm-phone' in s:
        print(f, 'already done'); continue
    R = [
        # accounts rows: a label on every cell (shown only in the phone card layout)
        ("<td>${esc(a.name || '')}</td><td>${ago(a.lastSeen)}</td><td class=\"n\">${a.logins}</td><td class=\"n\">${a.games}</td><td class=\"n\">${a.wins}</td><td class=\"n\">${a.shards == null ? '—' : a.shards}</td><td>${date(a.created)}</td></tr>",
         "<td data-l=\"Name\">${esc(a.name || '')}</td><td data-l=\"Seen\">${ago(a.lastSeen)}</td><td class=\"n\" data-l=\"Sign-ins\">${a.logins}</td><td class=\"n\" data-l=\"Games\">${a.games}</td><td class=\"n\" data-l=\"Wins\">${a.wins}</td><td class=\"n\" data-l=\"Shards\">${a.shards == null ? '—' : a.shards}</td><td data-l=\"Joined\">${date(a.created)}</td></tr>"),
        # donation rows
        ("<tr class=\"sl-${x.status}\"><td>${ago(x.at)}</td><td>${esc(x.userId || x.name || '?')}</td><td class=\"n\">${x.amount ? x.amount + '฿' : '—'}</td>",
         "<tr class=\"sl-${x.status}\"><td data-l=\"When\">${ago(x.at)}</td><td data-l=\"Player\">${esc(x.userId || x.name || '?')}</td><td class=\"n\" data-l=\"Amount\">${x.amount ? x.amount + '฿' : '—'}</td>"),
        ("<td style=\"white-space:normal;min-width:240px\"><small>${x.ai ?", "<td class=\"seen\" style=\"white-space:normal;min-width:240px\"><small>${x.ai ?"),
        # tap a bar to see the day (touch screens have no hover)
        ("    const vb = e.target.closest('[data-slipview]'), ab = e.target.closest('[data-slipact]');",
         "    const col = e.target.closest('.chart .col'); if (col) { const was = col.classList.contains('on'); v.querySelectorAll('.chart .col.on').forEach((c) => c.classList.remove('on')); if (!was) col.classList.add('on'); }\n    const vb = e.target.closest('[data-slipview]'), ab = e.target.closest('[data-slipact]');"),
        (".adminsheet .col:hover .tip { display: block; }",
         ".adminsheet .col:hover .tip, .adminsheet .col.on .tip { display: block; }\n.adminsheet .col:first-child .tip, .adminsheet .col:nth-child(-n+6) .tip { left: 0; translate: 0 0; } .adminsheet .col:nth-last-child(-n+4) .tip { left: auto; right: 0; translate: 0 0; }\n"
         "/* adm-phone: the dashboard on phones */\n"
         ".modal.adminsheet { max-width: 100vw; overflow-x: hidden; }\n"
         ".adminsheet .two > div, .adminsheet .scroll { min-width: 0; max-width: 100%; }\n"
         "@media (max-width: 640px) {\n"
         "  .adminsheet .tiles { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }\n"
         "  .adminsheet .tile b { font-size: 16px; }\n"
         "  .adminsheet .chartwrap { padding-left: 18px; } .adminsheet .chart { height: 120px; gap: 1px; } .adminsheet .xaxis { gap: 1px; font-size: 10px; }\n"
         "  .adminsheet .scroll { max-height: none; overflow: visible; border: 0; }\n"
         "  .adminsheet table, .adminsheet tbody, .adminsheet tr, .adminsheet td { display: block; width: auto; }\n"
         "  .adminsheet thead { display: none; }\n"
         "  .adminsheet tr { display: flex; flex-wrap: wrap; gap: 4px 12px; padding: 10px; margin-bottom: 8px; background: #142050; border: 2px solid #2a3a80; }\n"
         "  .adminsheet td { border: 0; padding: 0; white-space: normal !important; min-width: 0 !important; text-align: left !important; font-size: 13px; }\n"
         "  .adminsheet td:first-child { flex-basis: 100%; font-size: 14px; }\n"
         "  .adminsheet td[data-l]::before { content: attr(data-l) ' '; color: #8b9bc8; font-family: inherit; font-size: 11px; }\n"
         "  .adminsheet td.n { font-size: 11px; }\n"
         "  .adminsheet td.seen, .adminsheet td:last-child { flex-basis: 100%; }\n"
         "  .adminsheet td.seen img { max-width: 100% !important; }\n"
         "  .adminsheet .admbtn { padding: 8px 12px; font-size: 13px; }\n"
         "}\n"),
    ]
    for a, b in R:
        assert s.count(a) == 1, (f, a[:70])
        s = s.replace(a, b, 1)
    open(f, 'w', encoding='utf8', newline='').write(s)
    print(f, 'ok')
