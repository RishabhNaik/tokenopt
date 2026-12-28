import {
  App,
  applyDocumentTheme,
  applyHostStyleVariables,
} from '@modelcontextprotocol/ext-apps';

interface DashboardData {
  repo: { key: string; label: string; root: string };
  repos: Array<{ key: string; label: string; root: string }>;
  config: { microskills: string; repomap: string; loopguard: string; shadow: boolean };
  usage: {
    folded_sessions: number;
    live_sessions: number;
    total_sessions: number;
    effective_tokens: number;
    input_tokens: number;
    cache_read_tokens: number;
    output_tokens: number;
    cache_hit_frac: number;
    requests: number;
  };
  repomap: { chars: number; commit: string };
  loopguard: { envelope: number | null; ended_green_turns: number; nudges: number; aborts: number; turns: number };
  microskills: { injected_lines: number; sessions_folded: number; facts: Array<{ fact: string; state: string; fire: string; injected: boolean }> };
  sessions: Array<{ session_id: string; transcript: string; title?: string; updated: number; has_transcript: boolean }>;
  global_transcripts: Array<{ session_id: string; transcript: string; title?: string; cwd?: string; mtime: number }>;
  selected: { session_id: string; transcript: string };
  changes?: {
    total_edits: number;
    hot_files: Array<{ path: string; base: string; edits: number; sessions: number }>;
    variable_candidates: Array<{ path: string; base: string; key: string; changes: number; sessions: number; recent_values: string[] }>;
  };
  flows?: {
    total_calls: number;
    candidates: Array<{ flow: string; count: number; sessions: number; hint: string }>;
  };
  timeline: {
    steps: Array<{
      step_index: number;
      ctx: number;
      fresh: number;
      cached: number;
      hit_frac: number;
      output: number;
      delta_ctx: number;
      tools: string[];
      events: string[];
    }>;
    summary: {
      steps?: number;
      peak_ctx?: number;
      final_ctx?: number;
      total_fresh?: number;
      total_cached?: number;
      total_output?: number;
      overall_hit_frac?: number;
      cache_misses?: number;
      miss_tokens?: number;
      compactions?: number;
      compacted_tokens?: number;
      top_spikes?: Array<{ step_index: number; delta_ctx: number; ctx: number; tools: string[] }>;
    };
  };
}

const app = new App({ name: 'TokenEconomizer', version: '0.1.0' }, {});
let currentData: DashboardData | null = null;
let selectedCwd = '';
let selectedTranscript = '';
let autoRefresh = true;
let timer: number | null = null;

function fmt(n: number | undefined | null): string {
  if (n == null || Number.isNaN(n)) return '0';
  const abs = Math.abs(n);
  if (abs >= 1e9) return `${(n / 1e9).toFixed(1)}B`;
  if (abs >= 1e6) return `${(n / 1e6).toFixed(1)}M`;
  if (abs >= 1e3) return `${(n / 1e3).toFixed(1)}k`;
  return `${Math.round(n)}`;
}

function pct(f: number | undefined | null): string {
  if (f == null || Number.isNaN(f)) return '0%';
  return `${(f * 100).toFixed(1)}%`;
}

function ago(tsSec: number | undefined): string {
  if (!tsSec) return '';
  const diff = Math.max(0, Math.floor(Date.now() / 1000 - tsSec));
  if (diff < 60) return 'just now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

function esc(s: string): string {
  return s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c] || c));
}

async function refresh(cwd = selectedCwd, transcript = selectedTranscript) {
  try {
    const res = await app.callServerTool({
      name: 'app_get_dashboard',
      arguments: { cwd, transcript },
    });
    if (res?.structuredContent) {
      currentData = res.structuredContent as unknown as DashboardData;
      selectedCwd = currentData.repo.root || '';
      selectedTranscript = currentData.selected?.transcript || '';
      render(currentData);
    }
  } catch (e) {
    // Ignore transient aborts on reload
  }
}

async function setConfig(key: string, value: string) {
  try {
    await app.callServerTool({
      name: 'app_set_config',
      arguments: { cwd: selectedCwd, key, value, globally: true },
    });
    await refresh();
  } catch (e) {
    // Ignore
  }
}

function renderTimelineSvg(steps: DashboardData['timeline']['steps']): string {
  if (!steps.length) {
    return '<div class="empty">No model steps in the selected transcript yet.</div>';
  }
  const w = 640;
  const h = 150;
  const pad = { l: 42, r: 10, t: 14, b: 22 };
  const pw = w - pad.l - pad.r;
  const ph = h - pad.t - pad.b;
  const maxCtx = Math.max(1, ...steps.map((s) => s.ctx));
  const bw = Math.max(3, Math.min(18, pw / steps.length - 2));
  const stepX = pw / steps.length;

  let bars = '';
  for (let i = 0; i < steps.length; i++) {
    const s = steps[i];
    const x = pad.l + i * stepX + (stepX - bw) / 2;
    const cachedH = (s.cached / maxCtx) * ph;
    const freshH = (s.fresh / maxCtx) * ph;
    const yCached = pad.t + ph - cachedH;
    const yFresh = yCached - freshH;
    const isMiss = s.events.includes('cache_miss');
    const isCompact = s.events.includes('compaction');
    const freshColor = isMiss ? 'var(--color-text-danger, #ef4444)' : '#f59e0b';
    const title = `Call ${s.step_index}: ${fmt(s.ctx)} total (${fmt(s.cached)} reused, ${fmt(s.fresh)} new, ${pct(s.hit_frac)} cached)`;
    bars += `<g><title>${esc(title)}</title>`;
    if (cachedH > 0) {
      bars += `<rect x="${x.toFixed(1)}" y="${yCached.toFixed(1)}" width="${bw.toFixed(1)}" height="${cachedH.toFixed(1)}" fill="#22c55e" opacity="0.85" rx="1"/>`;
    }
    if (freshH > 0) {
      bars += `<rect x="${x.toFixed(1)}" y="${yFresh.toFixed(1)}" width="${bw.toFixed(1)}" height="${freshH.toFixed(1)}" fill="${freshColor}" opacity="0.9" rx="1"/>`;
    }
    if (isCompact) {
      bars += `<circle cx="${(x + bw / 2).toFixed(1)}" cy="${pad.t + 4}" r="3" fill="#3b82f6"/>`;
    }
    bars += `</g>`;
  }

  return `
    <svg viewBox="0 0 ${w} ${h}" class="chart" preserveAspectRatio="none">
      <line x1="${pad.l}" y1="${pad.t}" x2="${pad.l}" y2="${pad.t + ph}" stroke="var(--color-border-primary, #333)" stroke-width="1"/>
      <line x1="${pad.l}" y1="${pad.t + ph}" x2="${w - pad.r}" y2="${pad.t + ph}" stroke="var(--color-border-primary, #333)" stroke-width="1"/>
      <text x="${pad.l - 4}" y="${pad.t + 8}" text-anchor="end" class="axis">${fmt(maxCtx)}</text>
      <text x="${pad.l - 4}" y="${pad.t + ph}" text-anchor="end" class="axis">0</text>
      <text x="${pad.l}" y="${h - 4}" class="axis">Call ${steps[0].step_index}</text>
      <text x="${w - pad.r}" y="${h - 4}" text-anchor="end" class="axis">Call ${steps[steps.length - 1].step_index}</text>
      ${bars}
    </svg>
    <div class="legend">
      <span><i style="background:#22c55e"></i>Reused from cache</span>
      <span><i style="background:#f59e0b"></i>New input</span>
      <span><i style="background:var(--color-text-danger,#ef4444)"></i>Cache reset (re-sent)</span>
      <span><i style="background:#3b82f6;border-radius:50%"></i>Compacted</span>
    </div>
  `;
}

function render(d: DashboardData) {
  const root = document.getElementById('app')!;
  const u = d.usage;
  const sm = d.timeline?.summary || {};
  const steps = d.timeline?.steps || [];

  const allTraces: Array<{ label: string; value: string }> = [];
  const seenTp = new Set<string>();
  for (const s of d.sessions) {
    if (s.has_transcript && !seenTp.has(s.transcript)) {
      seenTp.add(s.transcript);
      const when = ago(s.updated);
      const name = s.title || `Chat ${s.session_id.slice(0, 8)}`;
      allTraces.push({ label: `${name}${when ? ` (${when})` : ''}`, value: s.transcript });
    }
  }
  for (const g of d.global_transcripts) {
    if (!seenTp.has(g.transcript)) {
      seenTp.add(g.transcript);
      const when = ago(g.mtime);
      const name = g.title || `Chat ${g.session_id.slice(0, 8)}`;
      allTraces.push({ label: `${name}${when ? ` (${when})` : ''}`, value: g.transcript });
    }
  }

  const flagged = steps.filter((s) => s.events.includes('cache_miss') || s.events.includes('compaction'));
  const spikes = sm.top_spikes || [];
  const formatEvents = (evs: string[]) =>
    evs
      .filter((e) => e === 'cache_miss' || e === 'compaction')
      .map((e) => (e === 'cache_miss' ? 'Cache reset' : 'Compacted'))
      .join(', ');

  root.innerHTML = `
    <header class="hdr">
      <div>
        <h1>TokenEconomizer</h1>
        <div class="sub">Project: ${esc(d.repo.label)}</div>
      </div>
      <div class="controls">
        <select id="repoSel" title="Switch Project">
          ${d.repos.map((r) => `<option value="${esc(r.root)}" ${r.key === d.repo.key ? 'selected' : ''}>${esc(r.label)}</option>`).join('')}
        </select>
        <select id="traceSel" title="Switch Conversation">
          ${allTraces.map((t) => `<option value="${esc(t.value)}" ${t.value === d.selected.transcript ? 'selected' : ''}>${esc(t.label)}</option>`).join('')}
        </select>
        <button id="refreshBtn" title="Refresh now">↻</button>
        <label class="chk"><input type="checkbox" id="autoChk" ${autoRefresh ? 'checked' : ''}/> Live</label>
      </div>
    </header>

    <section class="kpis">
      <div class="card">
        <div class="k">Tokens Used (Project)</div>
        <div class="v">${fmt(u.effective_tokens)}</div>
        <div class="s">${u.total_sessions} chat(s) · ${u.requests} model calls</div>
      </div>
      <div class="card">
        <div class="k">Cache Savings (This Chat)</div>
        <div class="v">${pct(sm.overall_hit_frac)}</div>
        <div class="s">${fmt(sm.total_cached)} reused · ${fmt(sm.total_fresh)} new</div>
      </div>
      <div class="card">
        <div class="k">Cache Resets</div>
        <div class="v ${(sm.cache_misses || 0) > 0 ? 'warn' : ''}">${sm.cache_misses || 0}</div>
        <div class="s">${sm.cache_misses ? `${fmt(sm.miss_tokens)} re-sent from scratch` : 'No unexpected resets'}</div>
      </div>
      <div class="card">
        <div class="k">Chat Memory Size</div>
        <div class="v">${fmt(sm.final_ctx || sm.peak_ctx)}</div>
        <div class="s">peak ${fmt(sm.peak_ctx)} · ${sm.compactions || 0} compaction(s)</div>
      </div>
    </section>

    <section class="panel">
      <div class="ptitle">Chat Memory Over Time (${sm.steps || 0} model calls)</div>
      ${renderTimelineSvg(steps)}
    </section>

    <section class="grid2">
      <div class="panel">
        <div class="ptitle">Cache Resets &amp; Compactions</div>
        ${flagged.length ? `<table><thead><tr><th>Call #</th><th>What Happened</th><th>Chat Size</th><th>Triggered By</th></tr></thead><tbody>
          ${flagged.map((s) => `<tr><td>${s.step_index}</td><td>${esc(formatEvents(s.events))}</td><td>${fmt(s.ctx)}</td><td>${esc(s.tools.slice(0, 3).join(', ') || '-')}</td></tr>`).join('')}
        </tbody></table>` : '<div class="empty">No cache resets or compactions in this chat.</div>'}
      </div>
      <div class="panel">
        <div class="ptitle">Biggest Memory Spikes</div>
        ${spikes.length ? `<table><thead><tr><th>Call #</th><th>Added</th><th>Chat Size</th><th>Triggered By</th></tr></thead><tbody>
          ${spikes.map((s) => `<tr><td>${s.step_index}</td><td>+${fmt(s.delta_ctx)}</td><td>${fmt(s.ctx)}</td><td>${esc(s.tools.slice(0, 3).join(', ') || '-')}</td></tr>`).join('')}
        </tbody></table>` : '<div class="empty">No large memory spikes yet.</div>'}
      </div>
    </section>

    <section class="grid2">
      <div class="panel">
        <div class="ptitle">Protections (Global)</div>
        <div class="toggles">
          <button class="tog ${d.config.microskills !== 'off' ? 'on' : ''}" data-k="microskills" data-v="${d.config.microskills !== 'off' ? 'off' : 'on'}">
            Learned Facts: ${esc(d.config.microskills)}
          </button>
          <button class="tog ${d.config.repomap !== 'off' ? 'on' : ''}" data-k="repomap" data-v="${d.config.repomap !== 'off' ? 'off' : 'on'}">
            Code Map: ${esc(d.config.repomap)}
          </button>
          <button class="tog ${d.config.loopguard !== 'off' ? 'on' : ''}" data-k="loopguard" data-v="${d.config.loopguard !== 'off' ? 'off' : 'nudge'}">
            Loop Guard: ${esc(d.config.loopguard)}
          </button>
        </div>
        <div class="s" style="margin-top:8px">
          Loop Guard: ${d.loopguard.ended_green_turns} clean turn(s) · ${d.loopguard.nudges} redirect(s) · Code Map: ${d.repomap.chars ? `${Math.round(d.repomap.chars / 4)} tok` : 'pending'}
        </div>
      </div>
      <div class="panel">
        <div class="ptitle">Learned Project Facts (${d.microskills.injected_lines} active)</div>
        ${d.microskills.facts.length ? `<ul class="facts">${d.microskills.facts.slice(0, 6).map((f) => `<li><span class="badge">${esc(f.state)}</span> ${esc(f.fact)}</li>`).join('')}</ul>` : '<div class="empty">No facts learned for this project yet.</div>'}
      </div>
    </section>

    <section class="panel" style="margin-top:10px">
      <div class="ptitle">Repeated Edits &amp; Variable Candidates (${d.changes?.total_edits || 0} edit(s) logged)</div>
      ${d.changes?.variable_candidates?.length ? `<table><thead><tr><th>Key</th><th>File</th><th>Edits</th><th>Recent Values</th></tr></thead><tbody>
        ${d.changes.variable_candidates.map((c) => `<tr><td><b>${esc(c.key)}</b></td><td>${esc(c.base)}</td><td>${c.changes}x</td><td>${esc(c.recent_values.join(' → '))}</td></tr>`).join('')}
      </tbody></table>` : '<div class="empty">No repeated hardcoded value changes detected yet — edits are logged automatically.</div>'}
      ${d.changes?.hot_files?.length ? `<div class="s" style="margin-top:6px">Hot files: ${d.changes.hot_files.slice(0, 4).map((h) => `${esc(h.base)} (${h.edits}x)`).join(', ')}</div>` : ''}
    </section>

    <section class="panel" style="margin-top:10px">
      <div class="ptitle">Redundant Flows — Automation Candidates (${d.flows?.total_calls || 0} action(s) tracked)</div>
      ${d.flows?.candidates?.length ? `<table><thead><tr><th>Repeated Flow</th><th>Times</th><th>Chats</th><th>How to Automate</th></tr></thead><tbody>
        ${d.flows.candidates.map((f) => `<tr><td><b>${esc(f.flow)}</b></td><td>${f.count}x</td><td>${f.sessions}</td><td>${esc(f.hint)}</td></tr>`).join('')}
      </tbody></table>` : '<div class="empty">No repeated workflows detected yet — tool sequences are tracked automatically.</div>'}
    </section>
  `;

  document.getElementById('repoSel')?.addEventListener('change', (e) => {
    const val = (e.target as HTMLSelectElement).value;
    selectedCwd = val;
    selectedTranscript = '';
    refresh(val, '');
  });
  document.getElementById('traceSel')?.addEventListener('change', (e) => {
    const val = (e.target as HTMLSelectElement).value;
    selectedTranscript = val;
    refresh(selectedCwd, val);
  });
  document.getElementById('refreshBtn')?.addEventListener('click', () => refresh());
  document.getElementById('autoChk')?.addEventListener('change', (e) => {
    autoRefresh = (e.target as HTMLInputElement).checked;
    resetTimer();
  });
  document.querySelectorAll<HTMLButtonElement>('.tog').forEach((btn) => {
    btn.addEventListener('click', () => setConfig(btn.dataset.k!, btn.dataset.v!));
  });
}

function resetTimer() {
  if (timer !== null) window.clearInterval(timer);
  timer = autoRefresh ? window.setInterval(() => refresh(), 5000) : null;
}

app.ontoolresult = (result) => {
  if (result?.structuredContent) {
    currentData = result.structuredContent as unknown as DashboardData;
    selectedCwd = currentData.repo.root || '';
    selectedTranscript = currentData.selected?.transcript || '';
    render(currentData);
  }
};

app.onhostcontextchanged = (ctx) => {
  if (ctx.theme) applyDocumentTheme(ctx.theme);
  if (ctx.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
};

async function init() {
  await app.connect();
  const ctx = app.getHostContext();
  if (ctx?.theme) applyDocumentTheme(ctx.theme);
  if (ctx?.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
  if (!currentData) {
    await refresh();
  }
  resetTimer();
}

init();
