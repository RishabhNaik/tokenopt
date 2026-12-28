import * as esbuild from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';

const res = await esbuild.build({
  entryPoints: ['app.ts'],
  bundle: true,
  minify: true,
  write: false,
  format: 'iife',
  target: 'es2022',
});

const js = res.outputFiles[0].text;
const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>TokenEconomizer</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 12px;
    background: var(--color-background-primary, #111317);
    color: var(--color-text-primary, #e5e7eb);
    font-family: var(--font-sans, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif);
    font-size: 12px; line-height: 1.4;
  }
  .hdr { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 12px; }
  h1 { margin: 0; font-size: 15px; font-weight: 600; }
  .sub { font-size: 11px; color: var(--color-text-secondary, #9ca3af); }
  .controls { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
  select, button {
    background: var(--color-background-secondary, #1c1f26);
    color: var(--color-text-primary, #e5e7eb);
    border: 1px solid var(--color-border-primary, #2e333d);
    border-radius: 6px; padding: 4px 8px; font-size: 11px; cursor: pointer;
  }
  .chk { display: inline-flex; align-items: center; gap: 4px; font-size: 11px; color: var(--color-text-secondary, #9ca3af); }
  .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(135px, 1fr)); gap: 8px; margin-bottom: 12px; }
  .card, .panel {
    background: var(--color-background-secondary, #181b20);
    border: 1px solid var(--color-border-primary, #2a2f3a);
    border-radius: 8px; padding: 10px;
  }
  .k { font-size: 11px; color: var(--color-text-secondary, #9ca3af); }
  .v { font-size: 18px; font-weight: 600; margin: 2px 0; }
  .v.warn { color: var(--color-text-danger, #ef4444); }
  .s { font-size: 11px; color: var(--color-text-secondary, #9ca3af); }
  .panel { margin-bottom: 10px; }
  .ptitle { font-size: 12px; font-weight: 600; margin-bottom: 8px; }
  .chart { width: 100%; height: 150px; display: block; }
  .axis { fill: var(--color-text-secondary, #9ca3af); font-size: 10px; }
  .legend { display: flex; flex-wrap: wrap; gap: 12px; font-size: 11px; color: var(--color-text-secondary, #9ca3af); margin-top: 4px; }
  .legend i { display: inline-block; width: 9px; height: 9px; margin-right: 4px; border-radius: 2px; vertical-align: middle; }
  .grid2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; }
  table { width: 100%; border-collapse: collapse; font-size: 11px; }
  th, td { text-align: left; padding: 4px 6px; border-bottom: 1px solid var(--color-border-primary, #2a2f3a); }
  th { color: var(--color-text-secondary, #9ca3af); font-weight: 500; }
  .empty { color: var(--color-text-secondary, #9ca3af); font-size: 11px; padding: 6px 0; }
  .toggles { display: flex; flex-wrap: wrap; gap: 6px; }
  .tog.on { border-color: #22c55e; }
  .facts { margin: 0; padding-left: 16px; font-size: 11px; }
  .facts li { margin-bottom: 4px; }
  .badge { display: inline-block; padding: 1px 5px; border-radius: 4px; background: var(--color-background-tertiary, #252a34); font-size: 10px; margin-right: 4px; }
</style>
</head>
<body>
<div id="app"><div class="empty">Connecting to TokenEconomizer…</div></div>
<script>${js}</script>
</body>
</html>
`;

const outPath = path.resolve('..', 'app.html');
fs.writeFileSync(outPath, html, 'utf8');
console.log('Built', outPath, html.length, 'bytes');
