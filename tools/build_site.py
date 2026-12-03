import argparse
import html
import json
import os
import statistics
import sys
from datetime import datetime, timezone

TOTAL_COMPOUNDS = 379
MAX_TARGET_CHIPS = 3
MAX_DETAIL_GENES = 15
MAX_SEARCH_GENES = 30
LATEST_LIMIT = 5

BRAND_ICON_SVG = (
    "<svg class=\"brand-mark\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\" "
    "fill=\"none\" aria-hidden=\"true\">"
    "<circle cx=\"8.5\" cy=\"12\" r=\"5.5\" stroke=\"currentColor\" stroke-width=\"1.8\"/>"
    "<circle cx=\"15.5\" cy=\"12\" r=\"5.5\" stroke=\"#4fd18b\" stroke-width=\"1.8\"/>"
    "<circle cx=\"8.5\" cy=\"12\" r=\"1.7\" fill=\"currentColor\"/>"
    "<circle cx=\"15.5\" cy=\"12\" r=\"1.7\" fill=\"#4fd18b\"/>"
    "</svg>"
)

SEARCH_ICON_SVG = (
    "<svg class=\"search-icon\" width=\"16\" height=\"16\" viewBox=\"0 0 24 24\" "
    "fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" "
    "stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\">"
    "<circle cx=\"11\" cy=\"11\" r=\"7\"/>"
    "<line x1=\"20\" y1=\"20\" x2=\"16.2\" y2=\"16.2\"/>"
    "</svg>"
)

CHEVRON_GLYPH = "<span class=\"chevron\" aria-hidden=\"true\">&#9656;</span>"

CSS = """:root{
  color-scheme:dark;
  --bg:#090d12;
  --bg-elevated:#10161f;
  --bg-subtle:#161f2b;
  --bg-hover:#1b2635;
  --border:#223042;
  --border-strong:#344862;
  --ink:#edf2f7;
  --ink-secondary:#b6c4d4;
  --ink-muted:#7f93a8;
  --up:#4fd18b;
  --up-bg:rgba(79,209,139,0.12);
  --up-border:rgba(79,209,139,0.28);
  --down:#f28b79;
  --down-bg:rgba(242,139,121,0.12);
  --down-border:rgba(242,139,121,0.28);
  --accent:#63b3ed;
  --accent-bg:rgba(99,179,237,0.10);
  --radius-sm:6px;
  --radius:10px;
  --radius-lg:14px;
  --font-sans:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  --font-mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;
}
*{box-sizing:border-box}
[hidden]{display:none !important}
html{scroll-behavior:smooth}
body{
  margin:0;
  min-height:100vh;
  display:flex;
  flex-direction:column;
  font-family:var(--font-sans);
  font-size:15px;
  line-height:1.6;
  color:var(--ink);
  background:radial-gradient(ellipse 90% 420px at 50% -140px,rgba(79,209,139,0.07),transparent 70%),var(--bg);
  -webkit-font-smoothing:antialiased;
}
.skip-link{
  position:absolute;
  left:-9999px;
  top:0;
  background:var(--up);
  color:#07140d;
  font-weight:600;
  padding:10px 16px;
  border-radius:0 0 var(--radius-sm) 0;
  z-index:100;
}
.skip-link:focus{left:0}
a{color:var(--up);text-decoration:none}
a:hover{text-decoration:underline}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.site-header{
  position:sticky;
  top:0;
  z-index:40;
  background:rgba(9,13,18,0.86);
  backdrop-filter:blur(12px);
  -webkit-backdrop-filter:blur(12px);
  border-bottom:1px solid var(--border);
}
.header-inner{
  max-width:1120px;
  margin:0 auto;
  padding:0 24px;
  min-height:62px;
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:20px;
  flex-wrap:wrap;
}
.brand{
  display:inline-flex;
  align-items:center;
  gap:10px;
  font-weight:700;
  font-size:17px;
  letter-spacing:-0.02em;
  color:var(--ink);
  text-decoration:none;
}
.brand:hover{text-decoration:none;opacity:0.92}
.brand span{color:var(--up)}
.brand-mark{flex-shrink:0}
.site-nav{display:flex;align-items:center;gap:6px}
.site-nav a{
  color:var(--ink-secondary);
  text-decoration:none;
  font-size:14px;
  font-weight:500;
  padding:7px 13px;
  border-radius:var(--radius-sm);
  transition:background-color 0.15s ease,color 0.15s ease;
}
.site-nav a:hover{
  color:var(--ink);
  background:var(--bg-subtle);
  text-decoration:none;
}
.site-nav a[aria-current="page"]{
  color:var(--ink);
  background:var(--bg-subtle);
  box-shadow:inset 0 0 0 1px var(--border);
}
main{
  flex:1;
  width:100%;
  max-width:1120px;
  margin:0 auto;
  padding:36px 24px 64px;
}
.hero{padding:8px 0 32px}
.page-head{padding:4px 0 24px}
.eyebrow{
  font-family:var(--font-mono);
  font-size:11.5px;
  font-weight:600;
  letter-spacing:0.08em;
  text-transform:uppercase;
  color:var(--up);
  margin:0 0 12px;
}
h1{
  font-size:clamp(28px,3.8vw,40px);
  font-weight:700;
  letter-spacing:-0.03em;
  line-height:1.15;
  margin:0 0 14px;
  color:var(--ink);
  max-width:24ch;
}
.page-head h1{max-width:none}
h2{
  font-size:20px;
  font-weight:650;
  letter-spacing:-0.02em;
  line-height:1.3;
  margin:0 0 6px;
  color:var(--ink);
}
h3{
  font-size:15px;
  font-weight:650;
  letter-spacing:-0.01em;
  margin:0 0 8px;
  color:var(--ink);
}
p{color:var(--ink-secondary);margin:0 0 14px}
.lead{
  font-size:16px;
  line-height:1.68;
  color:var(--ink-secondary);
  max-width:68ch;
  margin:0;
}
.hero-actions{
  display:flex;
  align-items:center;
  gap:12px;
  flex-wrap:wrap;
  margin-top:24px;
}
.btn{
  display:inline-flex;
  align-items:center;
  justify-content:center;
  gap:8px;
  padding:10px 18px;
  border-radius:var(--radius-sm);
  font-size:14px;
  font-weight:600;
  line-height:1.2;
  cursor:pointer;
  border:1px solid transparent;
  transition:background-color 0.15s ease,border-color 0.15s ease,color 0.15s ease;
  text-decoration:none;
}
.btn:hover{text-decoration:none}
.btn-primary{
  background:var(--up);
  color:#07140d;
}
.btn-primary:hover{background:#66dc9c}
.btn-secondary{
  background:var(--bg-elevated);
  color:var(--ink);
  border-color:var(--border);
}
.btn-secondary:hover{
  background:var(--bg-subtle);
  border-color:var(--border-strong);
}
.btn-sm{
  padding:7px 12px;
  font-size:13px;
}
.overview-grid{
  display:grid;
  grid-template-columns:1.45fr repeat(3,1fr);
  gap:14px;
  margin:0 0 40px;
}
.metric-card{
  background:var(--bg-elevated);
  border:1px solid var(--border);
  border-radius:var(--radius-lg);
  padding:18px 20px;
  display:flex;
  flex-direction:column;
  justify-content:space-between;
  gap:10px;
}
.metric-primary{
  background:linear-gradient(160deg,rgba(79,209,139,0.08),rgba(16,22,31,0.96) 55%);
  border-color:var(--up-border);
}
.metric-label{
  font-family:var(--font-mono);
  font-size:11.5px;
  text-transform:uppercase;
  letter-spacing:0.06em;
  color:var(--ink-muted);
}
.metric-value-row{
  display:flex;
  align-items:baseline;
  justify-content:space-between;
  gap:10px;
  flex-wrap:wrap;
}
.metric-value{
  font-family:var(--font-mono);
  font-size:28px;
  font-weight:700;
  letter-spacing:-0.02em;
  line-height:1.1;
  color:var(--ink);
  font-variant-numeric:tabular-nums;
}
.metric-primary .metric-value{color:var(--up)}
.metric-denom{
  font-size:16px;
  font-weight:500;
  color:var(--ink-muted);
}
.metric-pct{
  font-family:var(--font-mono);
  font-size:13px;
  font-weight:600;
  color:var(--up);
  background:var(--up-bg);
  border:1px solid var(--up-border);
  border-radius:var(--radius-sm);
  padding:2px 8px;
  font-variant-numeric:tabular-nums;
}
.metric-value-text{
  font-size:20px;
  font-weight:700;
  letter-spacing:-0.02em;
  line-height:1.2;
  color:var(--ink);
  word-break:break-word;
}
.metric-sub{
  font-size:13px;
  color:var(--ink-muted);
  margin:0;
  font-variant-numeric:tabular-nums;
}
.progress-track{
  width:100%;
  height:7px;
  background:var(--bg-subtle);
  border-radius:999px;
  overflow:hidden;
  border:1px solid var(--border);
}
.progress-fill{
  height:100%;
  background:var(--up);
  border-radius:999px;
  min-width:4px;
}
.section{margin:0 0 42px}
.section-head{
  display:flex;
  align-items:flex-end;
  justify-content:space-between;
  gap:16px;
  flex-wrap:wrap;
  margin-bottom:14px;
}
.section-sub{
  font-size:14px;
  color:var(--ink-muted);
  margin:0;
}
.section-link{
  font-size:14px;
  font-weight:600;
  color:var(--up);
  white-space:nowrap;
}
.table-shell{
  background:var(--bg-elevated);
  border:1px solid var(--border);
  border-radius:var(--radius-lg);
  overflow:hidden;
}
.table-scroll{overflow-x:auto}
table{
  width:100%;
  border-collapse:collapse;
  font-size:14px;
}
thead th{
  position:sticky;
  top:0;
  z-index:2;
  background:var(--bg-subtle);
  color:var(--ink-muted);
  font-family:var(--font-mono);
  font-size:11.5px;
  font-weight:600;
  text-transform:uppercase;
  letter-spacing:0.05em;
  text-align:left;
  padding:11px 14px;
  border-bottom:1px solid var(--border);
  white-space:nowrap;
}
thead th.num,td.num{text-align:right;font-variant-numeric:tabular-nums}
tbody td{
  padding:12px 14px;
  border-bottom:1px solid var(--border);
  vertical-align:middle;
  color:var(--ink-secondary);
}
tbody tr:last-child td{border-bottom:none}
.data-row{transition:background-color 0.12s ease}
.data-row:hover{background:var(--bg-hover)}
.data-row.expandable{cursor:pointer}
.data-row.is-open{background:var(--bg-subtle)}
.drug-name{
  font-weight:650;
  color:var(--ink);
  white-space:nowrap;
}
.moa-cell{
  color:var(--ink-secondary);
  min-width:170px;
}
.tag-list{
  display:flex;
  flex-wrap:wrap;
  gap:5px;
  align-items:center;
  min-width:130px;
}
.tag{
  display:inline-block;
  font-family:var(--font-mono);
  font-size:12px;
  color:var(--ink-secondary);
  background:var(--bg-subtle);
  border:1px solid var(--border);
  border-radius:5px;
  padding:2px 7px;
  line-height:1.35;
  white-space:nowrap;
}
.tag-more{
  color:var(--accent);
  background:var(--accent-bg);
  border-color:rgba(99,179,237,0.28);
}
.balance-wrap{
  display:flex;
  flex-direction:column;
  gap:5px;
  min-width:136px;
}
.balance-nums{
  display:flex;
  justify-content:space-between;
  gap:10px;
  font-family:var(--font-mono);
  font-size:12.5px;
  font-weight:600;
  font-variant-numeric:tabular-nums;
}
.balance-track{
  width:100%;
  height:6px;
  background:var(--bg-subtle);
  border-radius:999px;
  overflow:hidden;
  display:flex;
}
.balance-bar{
  height:100%;
  display:flex;
  overflow:hidden;
  border-radius:999px;
  min-width:4px;
}
.balance-up{background:var(--up);height:100%}
.balance-down{background:var(--down);height:100%}
.up{color:var(--up)}
.down{color:var(--down)}
.num-mono{
  font-family:var(--font-mono);
  font-weight:600;
  font-size:13.5px;
}
.gene-chip{
  display:inline-block;
  font-family:var(--font-mono);
  font-size:12px;
  font-weight:600;
  padding:2px 8px;
  border-radius:5px;
  white-space:nowrap;
  line-height:1.4;
}
.gene-up{
  color:var(--up);
  background:var(--up-bg);
  border:1px solid var(--up-border);
}
.gene-down{
  color:var(--down);
  background:var(--down-bg);
  border:1px solid var(--down-border);
}
.muted{color:var(--ink-muted)}
.expand-col{width:38px;padding-right:4px}
.expand-btn{
  appearance:none;
  background:transparent;
  border:1px solid transparent;
  color:var(--ink-muted);
  width:28px;
  height:28px;
  border-radius:var(--radius-sm);
  display:inline-flex;
  align-items:center;
  justify-content:center;
  cursor:pointer;
  transition:background-color 0.15s ease,color 0.15s ease,transform 0.15s ease;
}
.expand-btn:hover{
  background:var(--bg-subtle);
  color:var(--ink);
  border-color:var(--border);
}
.expand-btn[aria-expanded="true"]{color:var(--up)}
.expand-btn[aria-expanded="true"] .chevron{transform:rotate(90deg)}
.chevron{transition:transform 0.15s ease}
.detail-row td{
  padding:0;
  background:#0c1118;
  border-bottom:1px solid var(--border);
}
.detail-panel{
  padding:18px 22px 20px 52px;
  display:flex;
  flex-direction:column;
  gap:16px;
}
.detail-top{
  display:grid;
  grid-template-columns:1.2fr 1fr;
  gap:18px;
  align-items:start;
}
.detail-label{
  font-family:var(--font-mono);
  font-size:11px;
  text-transform:uppercase;
  letter-spacing:0.06em;
  color:var(--ink-muted);
  margin:0 0 8px;
}
.detail-moa{
  margin:0 0 8px;
  font-size:14px;
  color:var(--ink);
}
.detail-stats{
  display:flex;
  flex-wrap:wrap;
  gap:16px;
  font-family:var(--font-mono);
  font-size:13px;
  font-variant-numeric:tabular-nums;
}
.detail-stat-item{
  background:var(--bg-elevated);
  border:1px solid var(--border);
  border-radius:var(--radius-sm);
  padding:7px 11px;
}
.detail-stat-item span{
  display:block;
  font-size:10.5px;
  text-transform:uppercase;
  letter-spacing:0.05em;
  color:var(--ink-muted);
}
.detail-genes-grid{
  display:grid;
  grid-template-columns:1fr 1fr;
  gap:16px;
}
.detail-gene-box{
  background:var(--bg-elevated);
  border:1px solid var(--border);
  border-radius:var(--radius);
  padding:12px 14px;
}
.gene-cloud{
  display:flex;
  flex-wrap:wrap;
  gap:6px;
  margin-top:6px;
}
.gene-more-note{
  font-family:var(--font-mono);
  font-size:11.5px;
  color:var(--ink-muted);
  margin-top:8px;
}
.toolbar{
  background:var(--bg-elevated);
  border:1px solid var(--border);
  border-radius:var(--radius-lg);
  padding:16px;
  margin-bottom:16px;
  display:flex;
  flex-direction:column;
  gap:12px;
}
.toolbar-controls{
  display:grid;
  grid-template-columns:1.6fr 1.15fr 1.15fr 0.55fr;
  gap:10px;
}
.search-wrap{
  position:relative;
  display:flex;
  align-items:center;
}
.search-icon{
  position:absolute;
  left:12px;
  color:var(--ink-muted);
  pointer-events:none;
}
.control-input,.control-select{
  width:100%;
  height:40px;
  padding:0 12px;
  border-radius:var(--radius-sm);
  border:1px solid var(--border);
  background:var(--bg);
  color:var(--ink);
  font-family:var(--font-sans);
  font-size:14px;
  transition:border-color 0.15s ease;
}
.control-input{padding-left:36px}
.control-input::placeholder{color:var(--ink-muted)}
.control-input:hover,.control-select:hover{border-color:var(--border-strong)}
.control-input:focus,.control-select:focus{border-color:var(--accent);outline:none}
.toolbar-meta{
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:12px;
  flex-wrap:wrap;
  padding-top:4px;
  border-top:1px solid var(--border);
}
.status-text{
  font-family:var(--font-mono);
  font-size:12.5px;
  color:var(--ink-muted);
  font-variant-numeric:tabular-nums;
}
.toolbar-actions{
  display:flex;
  align-items:center;
  gap:8px;
}
.sort-btn{
  appearance:none;
  background:none;
  border:none;
  padding:0;
  color:inherit;
  font:inherit;
  letter-spacing:inherit;
  text-transform:inherit;
  cursor:pointer;
  display:inline-flex;
  align-items:center;
  gap:5px;
}
.sort-btn:hover{color:var(--ink)}
th[aria-sort="ascending"] .sort-btn,th[aria-sort="descending"] .sort-btn{color:var(--up)}
.sort-ind{font-size:10px;opacity:0.75}
.empty-state{
  text-align:center;
  padding:42px 24px;
  color:var(--ink-muted);
}
.empty-state p{
  color:var(--ink-secondary);
  margin:0 0 14px;
}
.pager{
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:12px;
  flex-wrap:wrap;
  padding:12px 16px;
  border-top:1px solid var(--border);
  background:var(--bg-subtle);
}
.pager[hidden]{display:none}
.pager-info{
  font-family:var(--font-mono);
  font-size:12.5px;
  color:var(--ink-muted);
  font-variant-numeric:tabular-nums;
}
.pager-btns{display:flex;gap:8px}
.btn[disabled]{opacity:0.42;cursor:not-allowed}
.context-grid{
  display:grid;
  grid-template-columns:repeat(3,1fr);
  gap:14px;
}
.context-card{
  background:var(--bg-elevated);
  border:1px solid var(--border);
  border-radius:var(--radius-lg);
  padding:20px;
}
.context-card p{
  font-size:14px;
  margin:0;
  line-height:1.62;
}
.pipeline-steps{
  display:grid;
  grid-template-columns:repeat(3,1fr);
  gap:14px;
  margin:0 0 32px;
}
.step-card{
  background:var(--bg-elevated);
  border:1px solid var(--border);
  border-radius:var(--radius-lg);
  padding:20px;
}
.step-num{
  font-family:var(--font-mono);
  font-size:12px;
  font-weight:700;
  color:var(--up);
  margin-bottom:8px;
}
.step-card p{font-size:14px;margin:0}
.spec-grid{
  display:grid;
  grid-template-columns:1fr 1fr;
  gap:16px;
  margin:0 0 32px;
}
.panel{
  background:var(--bg-elevated);
  border:1px solid var(--border);
  border-radius:var(--radius-lg);
  padding:22px 24px;
}
.panel h2{margin-bottom:14px}
.spec-list{
  margin:0;
  display:grid;
  gap:12px;
}
.spec-row{
  display:grid;
  grid-template-columns:140px 1fr;
  gap:12px;
  padding-bottom:12px;
  border-bottom:1px solid var(--border);
  font-size:14px;
}
.spec-row:last-child{padding-bottom:0;border-bottom:none}
.spec-row dt{
  font-family:var(--font-mono);
  font-size:12px;
  color:var(--ink-muted);
}
.spec-row dd{
  margin:0;
  color:var(--ink-secondary);
}
.spec-row dd code{
  font-family:var(--font-mono);
  font-size:13px;
  color:var(--ink);
  background:var(--bg-subtle);
  padding:1px 6px;
  border-radius:4px;
}
.validation-grid{
  display:grid;
  grid-template-columns:1fr 1fr;
  gap:14px;
  margin-top:16px;
}
.val-card{
  background:var(--bg);
  border:1px solid var(--up-border);
  border-radius:var(--radius);
  padding:16px 18px;
}
.val-score{
  font-family:var(--font-mono);
  font-size:26px;
  font-weight:700;
  color:var(--up);
  font-variant-numeric:tabular-nums;
  line-height:1.15;
  margin:6px 0 4px;
}
.val-card p{font-size:13.5px;margin:0}
.limits-list{
  margin:10px 0 0;
  padding-left:20px;
  color:var(--ink-secondary);
  display:grid;
  gap:8px;
  font-size:14.5px;
}
.sources-grid{
  display:grid;
  grid-template-columns:1fr 1fr;
  gap:14px;
  margin-top:14px;
}
.source-card{
  display:block;
  background:var(--bg);
  border:1px solid var(--border);
  border-radius:var(--radius);
  padding:14px 16px;
  text-decoration:none;
  transition:border-color 0.15s ease,background-color 0.15s ease;
}
.source-card:hover{
  border-color:var(--up-border);
  background:var(--bg-subtle);
  text-decoration:none;
}
.source-title{
  display:block;
  font-weight:650;
  color:var(--ink);
  font-size:14.5px;
  margin-bottom:4px;
}
.source-id{
  display:block;
  font-family:var(--font-mono);
  font-size:12.5px;
  color:var(--up);
}
.site-footer{
  border-top:1px solid var(--border);
  background:var(--bg-elevated);
  margin-top:auto;
}
.footer-inner{
  max-width:1120px;
  margin:0 auto;
  padding:22px 24px;
  display:flex;
  align-items:flex-start;
  justify-content:space-between;
  gap:20px;
  flex-wrap:wrap;
  font-size:13px;
  color:var(--ink-muted);
}
.footer-disclaimer{max-width:66ch;margin:0;color:var(--ink-muted)}
.footer-meta{
  display:flex;
  align-items:center;
  gap:10px;
  flex-wrap:wrap;
  font-family:var(--font-mono);
  font-size:12px;
}
.footer-meta a{color:var(--ink-secondary)}
.footer-meta a:hover{color:var(--up)}
@media (max-width:960px){
  .overview-grid{grid-template-columns:repeat(2,1fr)}
  .toolbar-controls{grid-template-columns:1fr 1fr}
  .context-grid,.pipeline-steps,.spec-grid,.validation-grid,.sources-grid{grid-template-columns:1fr}
  .detail-top,.detail-genes-grid{grid-template-columns:1fr}
}
@media (max-width:640px){
  main{padding:24px 16px 48px}
  .header-inner{padding:10px 16px;gap:10px}
  .footer-inner{padding:18px 16px}
  .overview-grid,.toolbar-controls{grid-template-columns:1fr}
  .spec-row{grid-template-columns:1fr;gap:4px}
  .detail-panel{padding:16px}
  .hide-sm{display:none}
}
"""

RESULTS_SCRIPT = """(function(){
  const table = document.getElementById('results-table');
  if (!table) return;
  const tbody = table.querySelector('tbody');
  const dataEl = document.getElementById('screen-data');
  const detailsById = dataEl ? JSON.parse(dataEl.textContent || '{}') : {};
  const searchInput = document.getElementById('q');
  const moaSelect = document.getElementById('moa-filter');
  const sortSelect = document.getElementById('sort-by');
  const pageSizeSelect = document.getElementById('page-size');
  const statusEl = document.getElementById('result-status');
  const resetBtn = document.getElementById('reset-filters');
  const exportBtn = document.getElementById('export-csv');
  const emptyBox = document.getElementById('empty-state');
  const emptyResetBtn = document.getElementById('empty-reset');
  const pager = document.getElementById('pager');
  const pagerInfo = document.getElementById('pager-info');
  const prevBtn = document.getElementById('prev-page');
  const nextBtn = document.getElementById('next-page');
  const sortButtons = Array.from(table.querySelectorAll('.sort-btn'));

  function fmtInt(n){
    return Number(n || 0).toLocaleString('en-US');
  }

  function makeEl(tag, cls, text){
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function buildGeneBox(label, genes, totalCount, direction){
    const box = makeEl('div', 'detail-gene-box');
    box.appendChild(makeEl('div', 'detail-label', label));
    if (genes && genes.length){
      const cloud = makeEl('div', 'gene-cloud');
      const prefix = direction === 'up' ? '+' : '-';
      const cls = direction === 'up' ? 'gene-chip gene-up' : 'gene-chip gene-down';
      genes.forEach(function(g){
        cloud.appendChild(makeEl('span', cls, prefix + g));
      });
      box.appendChild(cloud);
    } else {
      box.appendChild(makeEl('div', 'gene-more-note', 'No ranked genes recorded.'));
    }
    const shown = genes ? genes.length : 0;
    if (totalCount > shown){
      box.appendChild(makeEl('div', 'gene-more-note', 'Showing top ' + shown + ' of ' + fmtInt(totalCount) + ' ' + label.toLowerCase() + '.'));
    }
    return box;
  }

  function buildDetailRow(item){
    const tr = makeEl('tr', 'detail-row');
    tr.id = item.detailId;
    const td = document.createElement('td');
    td.colSpan = 9;
    const panel = makeEl('div', 'detail-panel');
    const top = makeEl('div', 'detail-top');

    const left = document.createElement('div');
    left.appendChild(makeEl('div', 'detail-label', 'Targets & Mechanism'));
    left.appendChild(makeEl('p', 'detail-moa', item.moa || '-'));
    const targets = item.targets ? item.targets.split(', ').filter(Boolean) : [];
    if (targets.length){
      const tagList = makeEl('div', 'tag-list');
      targets.forEach(function(t){ tagList.appendChild(makeEl('span', 'tag', t)); });
      left.appendChild(tagList);
    } else {
      left.appendChild(makeEl('span', 'muted', '-'));
    }
    top.appendChild(left);

    const right = document.createElement('div');
    right.appendChild(makeEl('div', 'detail-label', 'Residual Response Summary'));
    const stats = makeEl('div', 'detail-stats');
    const ratio = item.down > 0 ? (item.up / item.down).toFixed(2) + ':1' : '-';
    [
      ['Total', fmtInt(item.total), ''],
      ['Upregulated', fmtInt(item.up), 'up'],
      ['Downregulated', fmtInt(item.down), 'down'],
      ['Up / Down', ratio, '']
    ].forEach(function(pair){
      const cell = makeEl('div', 'detail-stat-item');
      cell.appendChild(makeEl('span', pair[2], pair[0]));
      cell.appendChild(document.createTextNode(pair[1]));
      stats.appendChild(cell);
    });
    right.appendChild(stats);
    top.appendChild(right);
    panel.appendChild(top);

    const genesGrid = makeEl('div', 'detail-genes-grid');
    const rec = detailsById[item.detailId] || { u: [], d: [] };
    genesGrid.appendChild(buildGeneBox('Upregulated Residual Genes', rec.u || [], item.up, 'up'));
    genesGrid.appendChild(buildGeneBox('Downregulated Residual Genes', rec.d || [], item.down, 'down'));
    panel.appendChild(genesGrid);

    td.appendChild(panel);
    tr.appendChild(td);
    return tr;
  }

  const items = Array.from(tbody.querySelectorAll('tr.data-row')).map(function(row){
    const detailId = row.getAttribute('data-detail-id') || '';
    const rec = detailsById[detailId] || { u: [], d: [], x: '' };
    const drug = row.getAttribute('data-drug') || '';
    const moa = row.getAttribute('data-moa') || '';
    const targets = row.getAttribute('data-targets') || '';
    const upGenes = rec.u || [];
    const downGenes = rec.d || [];
    return {
      row: row,
      detailId: detailId,
      detail: null,
      drug: drug,
      drugLower: drug.toLowerCase(),
      moa: moa,
      moaLower: moa.toLowerCase(),
      targets: targets,
      up: Number(row.getAttribute('data-up') || 0),
      down: Number(row.getAttribute('data-down') || 0),
      total: Number(row.getAttribute('data-total') || 0),
      mtime: Number(row.getAttribute('data-mtime') || 0),
      topUp: upGenes[0] || '-',
      topDown: downGenes[0] || '-',
      search: (drug + ' ' + moa + ' ' + targets + ' ' + upGenes.join(' ') + ' ' + downGenes.join(' ') + ' ' + (rec.x || '')).toLowerCase()
    };
  });

  let currentPage = 1;
  let lastFiltered = items.slice();

  function setExpanded(item, expanded){
    const btn = item.row.querySelector('.expand-btn');
    if (btn) btn.setAttribute('aria-expanded', expanded ? 'true' : 'false');
    item.row.classList.toggle('is-open', expanded);
    if (expanded){
      if (!item.detail){
        item.detail = buildDetailRow(item);
      }
      if (item.row.nextSibling !== item.detail){
        item.row.parentNode.insertBefore(item.detail, item.row.nextSibling);
      }
      item.detail.hidden = false;
    } else if (item.detail){
      item.detail.hidden = true;
    }
  }

  items.forEach(function(item){
    item.row.addEventListener('click', function(ev){
      if (ev.target.closest('a')) return;
      const isOpen = item.row.classList.contains('is-open');
      setExpanded(item, !isOpen);
    });
  });

  function compareItems(a, b, mode){
    if (mode === 'total-desc') return (b.total - a.total) || a.drugLower.localeCompare(b.drugLower);
    if (mode === 'up-desc') return (b.up - a.up) || a.drugLower.localeCompare(b.drugLower);
    if (mode === 'down-desc') return (b.down - a.down) || a.drugLower.localeCompare(b.drugLower);
    if (mode === 'recent') return (b.mtime - a.mtime) || a.drugLower.localeCompare(b.drugLower);
    if (mode === 'moa-asc') return a.moaLower.localeCompare(b.moaLower) || a.drugLower.localeCompare(b.drugLower);
    if (mode === 'drug-desc') return b.drugLower.localeCompare(a.drugLower);
    if (mode === 'total-asc') return (a.total - b.total) || a.drugLower.localeCompare(b.drugLower);
    if (mode === 'up-asc') return (a.up - b.up) || a.drugLower.localeCompare(b.drugLower);
    if (mode === 'down-asc') return (a.down - b.down) || a.drugLower.localeCompare(b.drugLower);
    if (mode === 'moa-desc') return b.moaLower.localeCompare(a.moaLower) || a.drugLower.localeCompare(b.drugLower);
    return a.drugLower.localeCompare(b.drugLower);
  }

  function updateHeaderSortIndicators(mode){
    const map = {
      'drug-asc': ['drug', 'ascending'],
      'drug-desc': ['drug', 'descending'],
      'moa-asc': ['moa', 'ascending'],
      'moa-desc': ['moa', 'descending'],
      'up-desc': ['up', 'descending'],
      'up-asc': ['up', 'ascending'],
      'down-desc': ['down', 'descending'],
      'down-asc': ['down', 'ascending'],
      'total-desc': ['total', 'descending'],
      'total-asc': ['total', 'ascending']
    };
    const active = map[mode] || ['', 'none'];
    sortButtons.forEach(function(btn){
      const th = btn.closest('th');
      const key = btn.getAttribute('data-sort');
      const ind = btn.querySelector('.sort-ind');
      if (key === active[0]){
        th.setAttribute('aria-sort', active[1]);
        if (ind) ind.textContent = active[1] === 'ascending' ? '▲' : '▼';
      } else {
        th.setAttribute('aria-sort', 'none');
        if (ind) ind.textContent = '↕';
      }
    });
  }

  let activeSort = sortSelect ? sortSelect.value : 'drug-asc';

  function render(){
    const query = searchInput ? searchInput.value.trim().toLowerCase() : '';
    const tokens = query ? query.split(/\\s+/).filter(Boolean) : [];
    const moaVal = moaSelect ? moaSelect.value : '';
    const pageSizeRaw = pageSizeSelect ? pageSizeSelect.value : '25';
    const pageSize = pageSizeRaw === 'all' ? Math.max(items.length, 1) : Number(pageSizeRaw);

    const filtered = items.filter(function(item){
      if (moaVal && item.moa !== moaVal) return false;
      for (let i = 0; i < tokens.length; i++){
        if (item.search.indexOf(tokens[i]) === -1) return false;
      }
      return true;
    });

    filtered.sort(function(a, b){ return compareItems(a, b, activeSort); });
    lastFiltered = filtered;

    const totalFiltered = filtered.length;
    const totalPages = Math.max(1, Math.ceil(totalFiltered / pageSize));
    if (currentPage > totalPages) currentPage = totalPages;
    const startIdx = (currentPage - 1) * pageSize;
    const endIdx = Math.min(startIdx + pageSize, totalFiltered);
    const visibleSet = new Set(filtered.slice(startIdx, endIdx));
    const filteredSet = new Set(filtered);

    const frag = document.createDocumentFragment();
    filtered.forEach(function(item){
      const show = visibleSet.has(item);
      item.row.hidden = !show;
      if (!show){
        setExpanded(item, false);
      }
      frag.appendChild(item.row);
      if (item.detail) frag.appendChild(item.detail);
    });
    items.forEach(function(item){
      if (!filteredSet.has(item)){
        item.row.hidden = true;
        setExpanded(item, false);
        frag.appendChild(item.row);
        if (item.detail) frag.appendChild(item.detail);
      }
    });
    tbody.appendChild(frag);

    const hasFilters = Boolean(query || moaVal);
    if (resetBtn) resetBtn.hidden = !hasFilters;
    if (emptyBox){
      emptyBox.hidden = totalFiltered !== 0;
      const msg = emptyBox.querySelector('p');
      if (msg){
        msg.textContent = items.length === 0
          ? 'No screened compounds have been published yet.'
          : 'No compounds match your current search or mechanism filter.';
      }
      if (emptyResetBtn) emptyResetBtn.hidden = !hasFilters;
    }
    table.hidden = totalFiltered === 0;
    if (exportBtn) exportBtn.disabled = totalFiltered === 0;

    if (statusEl){
      if (items.length === 0){
        statusEl.textContent = '0 compounds published';
      } else if (totalFiltered === 0){
        statusEl.textContent = '0 of ' + items.length + ' compounds match';
      } else {
        statusEl.textContent = 'Showing ' + (startIdx + 1) + '–' + endIdx + ' of ' + totalFiltered + ' compounds' + (totalFiltered !== items.length ? ' (filtered from ' + items.length + ')' : '');
      }
    }

    if (pager){
      pager.hidden = totalPages <= 1;
      if (pagerInfo) pagerInfo.textContent = 'Page ' + currentPage + ' of ' + totalPages;
      if (prevBtn) prevBtn.disabled = currentPage <= 1;
      if (nextBtn) nextBtn.disabled = currentPage >= totalPages;
    }

    updateHeaderSortIndicators(activeSort);
  }

  function resetAll(){
    if (searchInput) searchInput.value = '';
    if (moaSelect) moaSelect.value = '';
    currentPage = 1;
    render();
    if (searchInput) searchInput.focus();
  }

  if (searchInput) searchInput.addEventListener('input', function(){ currentPage = 1; render(); });
  if (moaSelect) moaSelect.addEventListener('change', function(){ currentPage = 1; render(); });
  if (sortSelect) sortSelect.addEventListener('change', function(){ activeSort = sortSelect.value; currentPage = 1; render(); });
  if (pageSizeSelect) pageSizeSelect.addEventListener('change', function(){ currentPage = 1; render(); });
  if (resetBtn) resetBtn.addEventListener('click', resetAll);
  if (emptyResetBtn) emptyResetBtn.addEventListener('click', resetAll);
  if (prevBtn) prevBtn.addEventListener('click', function(){ if (currentPage > 1){ currentPage -= 1; render(); } });
  if (nextBtn) nextBtn.addEventListener('click', function(){ currentPage += 1; render(); });

  sortButtons.forEach(function(btn){
    btn.addEventListener('click', function(){
      const key = btn.getAttribute('data-sort');
      const defaults = { drug: 'drug-asc', moa: 'moa-asc', up: 'up-desc', down: 'down-desc', total: 'total-desc' };
      const flips = {
        'drug-asc': 'drug-desc',
        'drug-desc': 'drug-asc',
        'moa-asc': 'moa-desc',
        'moa-desc': 'moa-asc',
        'up-desc': 'up-asc',
        'up-asc': 'up-desc',
        'down-desc': 'down-asc',
        'down-asc': 'down-desc',
        'total-desc': 'total-asc',
        'total-asc': 'total-desc'
      };
      if (activeSort.indexOf(key + '-') === 0){
        activeSort = flips[activeSort] || defaults[key];
      } else {
        activeSort = defaults[key] || 'drug-asc';
      }
      if (sortSelect){
        const hasOpt = Array.from(sortSelect.options).some(function(o){ return o.value === activeSort; });
        if (hasOpt) sortSelect.value = activeSort;
      }
      currentPage = 1;
      render();
    });
  });

  function csvCell(val){
    const s = String(val == null ? '' : val);
    return /[",\\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  }

  if (exportBtn){
    exportBtn.addEventListener('click', function(){
      const lines = ['drug,mechanism,targets,genes_up,genes_down,total_genes,top_up,top_down'];
      lastFiltered.forEach(function(item){
        lines.push([
          item.drug,
          item.moa,
          item.targets,
          item.up,
          item.down,
          item.total,
          item.topUp,
          item.topDown
        ].map(csvCell).join(','));
      });
      const blob = new Blob([lines.join('\\n') + '\\n'], { type: 'text/csv;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'mitosis-mischief-screen-results.csv';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    });
  }

  render();
})();"""


def esc(value):
    if value is None or value == "":
        return "-"
    return html.escape(str(value), quote=True)


def fmt_int(value):
    return f"{int(value):,}"


def extract_genes(ranked, sign, limit):
    genes = []
    for token in ranked:
        if isinstance(token, str) and token.startswith(sign):
            symbol = token[1:].strip()
            if symbol:
                genes.append(symbol)
                if len(genes) >= limit:
                    break
    return genes


def parse_targets(raw_targets):
    if not raw_targets:
        return []
    return [part.strip() for part in str(raw_targets).split(",") if part.strip()]


def normalize_record(raw, mtime):
    drug = str(raw["drug"]).strip()
    moa_raw = raw.get("moa_fine")
    moa = str(moa_raw).strip() if moa_raw else ""
    targets_raw = raw.get("targets")
    targets_list = parse_targets(targets_raw)
    targets_text = ", ".join(targets_list)
    n_up = max(0, int(raw["n_up"]))
    n_down = max(0, int(raw["n_down"]))
    ranked = raw.get("ranked_residual_genes") or []
    up_genes = extract_genes(ranked, "+", MAX_SEARCH_GENES)
    down_genes = extract_genes(ranked, "-", MAX_SEARCH_GENES)
    return {
        "drug": drug,
        "moa_fine": moa,
        "targets_list": targets_list,
        "targets_text": targets_text,
        "n_up": n_up,
        "n_down": n_down,
        "total_genes": n_up + n_down,
        "up_genes": up_genes,
        "down_genes": down_genes,
        "top_up": up_genes[0] if up_genes else "-",
        "top_down": down_genes[0] if down_genes else "-",
        "_mtime": float(mtime),
    }


def load_results(mirror):
    records = []
    for name in sorted(os.listdir(mirror)):
        if name.endswith(".json"):
            path = os.path.join(mirror, name)
            with open(path, encoding="utf-8") as handle:
                raw = json.load(handle)
            records.append(normalize_record(raw, os.path.getmtime(path)))
    return records


def render_nav(active_file):
    links = [
        ("index.html", "Home"),
        ("results.html", "Results"),
        ("method.html", "Method"),
    ]
    nav_items = []
    for href, label in links:
        current = " aria-current=\"page\"" if href == active_file else ""
        nav_items.append(f"<a href=\"{href}\"{current}>{label}</a>")
    return (
        "<header class=\"site-header\">"
        "<div class=\"header-inner\">"
        f"<a class=\"brand\" href=\"index.html\">{BRAND_ICON_SVG}Mitosis <span>Mischief</span></a>"
        f"<nav class=\"site-nav\" aria-label=\"Primary\">{''.join(nav_items)}</nav>"
        "</div>"
        "</header>"
    )


def render_footer():
    return (
        "<footer class=\"site-footer\">"
        "<div class=\"footer-inner\">"
        "<p class=\"footer-disclaimer\">In silico predictions from a computational research model. "
        "Hypotheses for laboratory follow-up, not experimental measurements, clinical findings, or medical advice.</p>"
        "<div class=\"footer-meta\">"
        "<span>Mitosis Mischief</span>"
        "<span>&middot;</span>"
        "<span>AGPL-3.0</span>"
        "<span>&middot;</span>"
        "<a href=\"results.html\">Results</a>"
        "<a href=\"method.html\">Method</a>"
        "</div>"
        "</div>"
        "</footer>"
    )


def page(title, description, active_file, body):
    return (
        "<!DOCTYPE html>\n"
        "<html lang=\"en\">\n"
        "<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<meta name=\"description\" content=\"{esc(description)}\">\n"
        f"<title>{esc(title)} - Mitosis Mischief</title>\n"
        "<link rel=\"stylesheet\" href=\"style.css\">\n"
        "</head>\n"
        "<body>\n"
        "<a class=\"skip-link\" href=\"#main-content\">Skip to content</a>\n"
        + render_nav(active_file)
        + "\n<main id=\"main-content\">\n"
        + body
        + "\n</main>\n"
        + render_footer()
        + "\n</body>\n"
        "</html>\n"
    )


def render_target_chips(targets_list, limit):
    if not targets_list:
        return "<span class=\"muted\">-</span>"
    shown = targets_list[:limit] if limit is not None else targets_list
    remaining = len(targets_list) - len(shown)
    chips = [f"<span class=\"tag\">{esc(t)}</span>" for t in shown]
    if remaining > 0:
        full_title = esc(", ".join(targets_list))
        chips.append(f"<span class=\"tag tag-more\" title=\"{full_title}\">+{remaining}</span>")
    return f"<div class=\"tag-list\">{''.join(chips)}</div>"


def render_gene_chip(symbol, direction):
    if not symbol or symbol == "-":
        return "<span class=\"muted\">-</span>"
    prefix = "+" if direction == "up" else "-"
    cls = "gene-up" if direction == "up" else "gene-down"
    return f"<span class=\"gene-chip {cls}\">{prefix}{esc(symbol)}</span>"


def render_balance_cell(record, max_total):
    total = record["total_genes"]
    n_up = record["n_up"]
    n_down = record["n_down"]
    outer_pct = (total / max_total * 100.0) if max_total > 0 else 0.0
    up_share = (n_up / total * 100.0) if total > 0 else 0.0
    down_share = (n_down / total * 100.0) if total > 0 else 0.0
    return (
        "<div class=\"balance-wrap\">"
        "<div class=\"balance-nums\">"
        f"<span class=\"up\">+{fmt_int(n_up)}</span>"
        f"<span class=\"down\">-{fmt_int(n_down)}</span>"
        "</div>"
        "<div class=\"balance-track\" aria-hidden=\"true\">"
        f"<div class=\"balance-bar\" style=\"width:{outer_pct:.1f}%\">"
        f"<span class=\"balance-up\" style=\"width:{up_share:.1f}%\"></span>"
        f"<span class=\"balance-down\" style=\"width:{down_share:.1f}%\"></span>"
        "</div>"
        "</div>"
        "</div>"
    )


def render_compact_row(record, max_total):
    return (
        "<tr class=\"data-row\">"
        f"<td class=\"drug-name\">{esc(record['drug'])}</td>"
        f"<td class=\"moa-cell\">{esc(record['moa_fine'])}</td>"
        f"<td>{render_target_chips(record['targets_list'], MAX_TARGET_CHIPS)}</td>"
        f"<td>{render_balance_cell(record, max_total)}</td>"
        f"<td>{render_gene_chip(record['top_up'], 'up')}</td>"
        f"<td>{render_gene_chip(record['top_down'], 'down')}</td>"
        "</tr>"
    )


def render_result_row(record, idx, max_total):
    detail_id = f"detail-{idx}"
    return (
        f"<tr class=\"data-row expandable\" "
        f"data-detail-id=\"{detail_id}\" "
        f"data-drug=\"{esc(record['drug'])}\" "
        f"data-moa=\"{esc(record['moa_fine'])}\" "
        f"data-targets=\"{esc(record['targets_text'])}\" "
        f"data-up=\"{record['n_up']}\" "
        f"data-down=\"{record['n_down']}\" "
        f"data-total=\"{record['total_genes']}\" "
        f"data-mtime=\"{record['_mtime']:.3f}\">"
        "<td class=\"expand-col\">"
        f"<button type=\"button\" class=\"expand-btn\" aria-expanded=\"false\" "
        f"aria-controls=\"{detail_id}\" aria-label=\"Inspect {esc(record['drug'])}\">"
        f"{CHEVRON_GLYPH}</button>"
        "</td>"
        f"<td class=\"drug-name\">{esc(record['drug'])}</td>"
        f"<td class=\"moa-cell\">{esc(record['moa_fine'])}</td>"
        f"<td class=\"hide-sm\">{render_target_chips(record['targets_list'], MAX_TARGET_CHIPS)}</td>"
        f"<td class=\"num num-mono up\">{fmt_int(record['n_up'])}</td>"
        f"<td class=\"num num-mono down\">{fmt_int(record['n_down'])}</td>"
        f"<td class=\"hide-sm\">{render_balance_cell(record, max_total)}</td>"
        f"<td>{render_gene_chip(record['top_up'], 'up')}</td>"
        f"<td>{render_gene_chip(record['top_down'], 'down')}</td>"
        "</tr>"
    )


def serialize_details_json(ordered):
    payload = {}
    for idx, rec in enumerate(ordered):
        up_shown = rec["up_genes"][:MAX_DETAIL_GENES]
        down_shown = rec["down_genes"][:MAX_DETAIL_GENES]
        extra_genes = rec["up_genes"][MAX_DETAIL_GENES:] + rec["down_genes"][MAX_DETAIL_GENES:]
        entry = {"u": up_shown, "d": down_shown}
        if extra_genes:
            entry["x"] = " ".join(extra_genes)
        payload[f"detail-{idx}"] = entry
    return json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")


def compute_summary(records, total_compounds):
    count = len(records)
    pct = (count / total_compounds * 100.0) if total_compounds > 0 else 0.0
    mechanisms = sorted({r["moa_fine"] for r in records if r["moa_fine"]})
    totals = [r["total_genes"] for r in records]
    if totals:
        median_total = int(round(statistics.median(totals)))
        min_total = min(totals)
        max_total = max(totals)
        strongest = max(records, key=lambda r: (r["total_genes"], r["drug"].lower()))
    else:
        median_total = 0
        min_total = 0
        max_total = 0
        strongest = None
    return {
        "count": count,
        "total_compounds": total_compounds,
        "pct": pct,
        "mechanism_count": len(mechanisms),
        "median_total": median_total,
        "min_total": min_total,
        "max_total": max_total,
        "strongest": strongest,
    }


def index_body(records, stamp, total_compounds):
    summary = compute_summary(records, total_compounds)
    latest = sorted(records, key=lambda r: r["_mtime"], reverse=True)[:LATEST_LIMIT]
    max_total = max((r["total_genes"] for r in records), default=1)
    if latest:
        rows = "\n".join(render_compact_row(r, max_total) for r in latest)
        latest_block = (
            "<div class=\"table-shell\"><div class=\"table-scroll\">"
            "<table>"
            "<thead><tr>"
            "<th>Drug</th><th>Mechanism</th><th>Targets</th>"
            "<th>Residual Balance</th><th>Top Up</th><th>Top Down</th>"
            "</tr></thead>"
            f"<tbody>\n{rows}\n</tbody>"
            "</table>"
            "</div></div>"
        )
    else:
        latest_block = (
            "<div class=\"table-shell\"><div class=\"empty-state\">"
            "<p>No screened compounds have been published yet.</p>"
            "</div></div>"
        )

    if summary["strongest"] is not None:
        strongest_name = esc(summary["strongest"]["drug"])
        strongest_sub = (
            f"{fmt_int(summary['strongest']['total_genes'])} residual genes "
            f"(+{fmt_int(summary['strongest']['n_up'])} / -{fmt_int(summary['strongest']['n_down'])})"
        )
    else:
        strongest_name = "-"
        strongest_sub = "Awaiting first completed result"

    if summary["count"] > 0:
        median_val = fmt_int(summary["median_total"])
        median_sub = f"Range: {fmt_int(summary['min_total'])} to {fmt_int(summary['max_total'])} genes"
    else:
        median_val = "-"
        median_sub = "No completed compounds yet"

    bar_width = min(100.0, max(0.0, summary["pct"]))
    return (
        "<section class=\"hero\">"
        "<p class=\"eyebrow\">In Silico Perturbation Screen &middot; A549 Lung Adenocarcinoma &middot; 0.5 uM</p>"
        "<h1>A virtual drug screen against lung cancer cells</h1>"
        "<p class=\"lead\">Mitosis Mischief runs CellGemma, a Google DeepMind model predicting single-cell transcriptional "
        "responses to perturbations, across the Tahoe-100M compound library in A549 lung cancer cells on a private server. "
        "Each entry is a predicted residual gene-response fingerprint: a computational hypothesis for laboratory follow-up, "
        "not an experimental measurement or medical finding.</p>"
        "<div class=\"hero-actions\">"
        f"<a class=\"btn btn-primary\" href=\"results.html\">Explore {fmt_int(summary['count'])} screened compounds</a>"
        "<a class=\"btn btn-secondary\" href=\"method.html\">Read method &amp; validation</a>"
        "</div>"
        "</section>"
        "<section class=\"overview-grid\" aria-label=\"Screen summary\">"
        "<div class=\"metric-card metric-primary\">"
        "<div class=\"metric-label\">Library Progress</div>"
        "<div class=\"metric-value-row\">"
        f"<div class=\"metric-value\">{fmt_int(summary['count'])} <span class=\"metric-denom\">/ {fmt_int(summary['total_compounds'])}</span></div>"
        f"<span class=\"metric-pct\">{summary['pct']:.1f}%</span>"
        "</div>"
        f"<div class=\"progress-track\" role=\"progressbar\" aria-label=\"Screening progress\" "
        f"aria-valuenow=\"{summary['count']}\" aria-valuemin=\"0\" aria-valuemax=\"{summary['total_compounds']}\">"
        f"<div class=\"progress-fill\" style=\"width:{bar_width:.2f}%\"></div>"
        "</div>"
        f"<p class=\"metric-sub\">Updated {esc(stamp)}</p>"
        "</div>"
        "<div class=\"metric-card\">"
        "<div class=\"metric-label\">Mechanisms Covered</div>"
        f"<div class=\"metric-value\">{fmt_int(summary['mechanism_count'])}</div>"
        "<p class=\"metric-sub\">Distinct annotated MOA classes</p>"
        "</div>"
        "<div class=\"metric-card\">"
        "<div class=\"metric-label\">Median Signature Size</div>"
        f"<div class=\"metric-value\">{median_val}</div>"
        f"<p class=\"metric-sub\">{median_sub}</p>"
        "</div>"
        "<div class=\"metric-card\">"
        "<div class=\"metric-label\">Broadest Perturbation</div>"
        f"<div class=\"metric-value-text\">{strongest_name}</div>"
        f"<p class=\"metric-sub\">{strongest_sub}</p>"
        "</div>"
        "</section>"
        "<section class=\"section\">"
        "<div class=\"section-head\">"
        "<div><h2>Latest results</h2><p class=\"section-sub\">Most recently completed compounds from the screen.</p></div>"
        f"<a class=\"section-link\" href=\"results.html\">See all {fmt_int(summary['count'])} results &rarr;</a>"
        "</div>"
        + latest_block
        + "</section>"
        "<section class=\"section\" aria-label=\"Study framing\">"
        "<div class=\"context-grid\">"
        "<div class=\"context-card\">"
        "<h3>Residual gene signatures</h3>"
        "<p>Counts report genes ranked as shifted beyond the dataset-wide mean-shift response in A549 cells at 0.5 uM, "
        "highlighting compound-specific biology over generic cellular stress.</p>"
        "</div>"
        "<div class=\"context-card\">"
        "<h3>Pre-screen validation gate</h3>"
        "<p>Before unattended screening started, the local Q6_K runtime reproduced exact gene-sign agreement against "
        "Google's reference stack on both published validation benchmarks.</p>"
        "</div>"
        "<div class=\"context-card\">"
        "<h3>Non-clinical research scope</h3>"
        "<p>All outputs are in silico model hypotheses from one cell line and one concentration. They guide computational "
        "and wet-lab prioritization rather than clinical decisions.</p>"
        "</div>"
        "</div>"
        "</section>"
    )


def results_body(records, stamp, total_compounds):
    ordered = sorted(records, key=lambda r: r["drug"].lower())
    max_total = max((r["total_genes"] for r in ordered), default=1)
    moa_counts = {}
    for rec in ordered:
        moa = rec["moa_fine"]
        if moa:
            moa_counts[moa] = moa_counts.get(moa, 0) + 1
    moa_options = [f"<option value=\"\">All mechanisms ({len(ordered)})</option>"]
    for moa in sorted(moa_counts, key=str.lower):
        moa_options.append(f"<option value=\"{esc(moa)}\">{esc(moa)} ({moa_counts[moa]})</option>")

    rows_html = "\n".join(render_result_row(rec, idx, max_total) for idx, rec in enumerate(ordered))
    details_json = serialize_details_json(ordered)
    return (
        "<section class=\"page-head\">"
        f"<p class=\"eyebrow\">{fmt_int(len(ordered))} of {fmt_int(total_compounds)} Compounds Screened &middot; Updated {esc(stamp)}</p>"
        "<h1>Screen results</h1>"
        "<p class=\"lead\">Predicted residual gene responses in A549 lung cancer cells at 0.5 uM. "
        "Click any compound row to inspect full targets and top ranked upregulated or downregulated genes.</p>"
        "</section>"
        "<section class=\"toolbar\" aria-label=\"Filter and sort controls\">"
        "<div class=\"toolbar-controls\">"
        "<div class=\"search-wrap\">"
        + SEARCH_ICON_SVG
        + "<input id=\"q\" class=\"control-input\" type=\"search\" "
        "aria-label=\"Search compounds, mechanisms, targets, or genes\" "
        "placeholder=\"Search drug, target, MOA, gene...\">"
        "</div>"
        "<select id=\"moa-filter\" class=\"control-select\" aria-label=\"Filter by mechanism\">"
        + "".join(moa_options)
        + "</select>"
        "<select id=\"sort-by\" class=\"control-select\" aria-label=\"Sort results\">"
        "<option value=\"drug-asc\">Sort: Compound (A-Z)</option>"
        "<option value=\"total-desc\">Sort: Total genes (high-low)</option>"
        "<option value=\"up-desc\">Sort: Genes up (high-low)</option>"
        "<option value=\"down-desc\">Sort: Genes down (high-low)</option>"
        "<option value=\"recent\">Sort: Most recent</option>"
        "<option value=\"moa-asc\">Sort: Mechanism (A-Z)</option>"
        "</select>"
        "<select id=\"page-size\" class=\"control-select\" aria-label=\"Rows per page\">"
        "<option value=\"25\">25 / page</option>"
        "<option value=\"50\">50 / page</option>"
        "<option value=\"100\">100 / page</option>"
        "<option value=\"all\">Show all</option>"
        "</select>"
        "</div>"
        "<div class=\"toolbar-meta\">"
        f"<div id=\"result-status\" class=\"status-text\" aria-live=\"polite\">Showing {fmt_int(len(ordered))} compounds</div>"
        "<div class=\"toolbar-actions\">"
        "<button id=\"reset-filters\" type=\"button\" class=\"btn btn-secondary btn-sm\" hidden>Reset filters</button>"
        "<button id=\"export-csv\" type=\"button\" class=\"btn btn-secondary btn-sm\">Export CSV</button>"
        "</div>"
        "</div>"
        "</section>"
        "<div class=\"table-shell\">"
        "<div class=\"table-scroll\">"
        "<table id=\"results-table\">"
        "<thead><tr>"
        "<th class=\"expand-col\"><span class=\"muted\"></span></th>"
        "<th aria-sort=\"ascending\"><button type=\"button\" class=\"sort-btn\" data-sort=\"drug\">Drug <span class=\"sort-ind\">▲</span></button></th>"
        "<th aria-sort=\"none\"><button type=\"button\" class=\"sort-btn\" data-sort=\"moa\">Mechanism <span class=\"sort-ind\">↕</span></button></th>"
        "<th class=\"hide-sm\">Targets</th>"
        "<th class=\"num\" aria-sort=\"none\"><button type=\"button\" class=\"sort-btn\" data-sort=\"up\">Up <span class=\"sort-ind\">↕</span></button></th>"
        "<th class=\"num\" aria-sort=\"none\"><button type=\"button\" class=\"sort-btn\" data-sort=\"down\">Down <span class=\"sort-ind\">↕</span></button></th>"
        "<th class=\"hide-sm\" aria-sort=\"none\"><button type=\"button\" class=\"sort-btn\" data-sort=\"total\">Balance <span class=\"sort-ind\">↕</span></button></th>"
        "<th>Top Up</th>"
        "<th>Top Down</th>"
        "</tr></thead>"
        f"<tbody>\n{rows_html}\n</tbody>"
        "</table>"
        "<div id=\"empty-state\" class=\"empty-state\" hidden>"
        "<p>No compounds match your current search or mechanism filter.</p>"
        "<button id=\"empty-reset\" type=\"button\" class=\"btn btn-secondary btn-sm\">Clear filters</button>"
        "</div>"
        "</div>"
        "<div id=\"pager\" class=\"pager\" hidden>"
        "<span id=\"pager-info\" class=\"pager-info\">Page 1 of 1</span>"
        "<div class=\"pager-btns\">"
        "<button id=\"prev-page\" type=\"button\" class=\"btn btn-secondary btn-sm\">Previous</button>"
        "<button id=\"next-page\" type=\"button\" class=\"btn btn-secondary btn-sm\">Next</button>"
        "</div>"
        "</div>"
        "</div>"
        f"<script id=\"screen-data\" type=\"application/json\">{details_json}</script>"
        f"<script>\n{RESULTS_SCRIPT}\n</script>"
    )


def method_body():
    return (
        "<section class=\"page-head\">"
        "<p class=\"eyebrow\">Protocol &middot; Validation Gate &middot; Scientific Boundaries</p>"
        "<h1>Method</h1>"
        "<p class=\"lead\">How the virtual screen is configured, validated against the reference software stack, "
        "and bounded for scientific interpretation.</p>"
        "</section>"
        "<section class=\"pipeline-steps\" aria-label=\"Pipeline stages\">"
        "<div class=\"step-card\">"
        "<div class=\"step-num\">01 / INPUT CONTEXT</div>"
        "<h3>Compound &amp; Baseline Cell</h3>"
        "<p>Pairs each Tahoe-100M compound record (name, targets, mechanism, chemical structure) with the published "
        "A549 control expression profile at 0.5 uM.</p>"
        "</div>"
        "<div class=\"step-card\">"
        "<div class=\"step-num\">02 / LOCAL INFERENCE</div>"
        "<h3>Validated Quantized Engine</h3>"
        "<p>Runs CellGemma locally as a Q6_K GGUF model via llama.cpp with fixed decoding parameters "
        "(temperature 0.7, seed 42) on a private server.</p>"
        "</div>"
        "<div class=\"step-card\">"
        "<div class=\"step-num\">03 / RESIDUAL OUTPUT</div>"
        "<h3>Ranked Gene Signature</h3>"
        "<p>Emits ranked residual genes (+GENE / -GENE) beyond the dataset-wide mean-shift baseline. "
        "A stage 2 decoder can map lists into continuous expression changes.</p>"
        "</div>"
        "</section>"
        "<section class=\"spec-grid\">"
        "<div class=\"panel\">"
        "<h2>The model</h2>"
        "<dl class=\"spec-list\">"
        "<div class=\"spec-row\"><dt>Model</dt><dd>CellGemma (Google DeepMind, built on Gemma 4 E4B)</dd></div>"
        "<div class=\"spec-row\"><dt>License</dt><dd><code>Apache 2.0</code></dd></div>"
        "<div class=\"spec-row\"><dt>Stage 1 output</dt><dd>Ranked residual differentially expressed genes relative to a dataset-wide mean-shift baseline</dd></div>"
        "<div class=\"spec-row\"><dt>Stage 2 decoder</dt><dd>Optional dataset-specific expression decoder converting ranked gene lists into continuous expression shifts</dd></div>"
        "</dl>"
        "</div>"
        "<div class=\"panel\">"
        "<h2>The screen</h2>"
        "<dl class=\"spec-list\">"
        "<div class=\"spec-row\"><dt>Library</dt><dd>379-drug Tahoe-100M metadata library (human-approved drugs screened first)</dd></div>"
        "<div class=\"spec-row\"><dt>Cell context</dt><dd>A549 lung cancer cells using the model's published control sample</dd></div>"
        "<div class=\"spec-row\"><dt>Conditions</dt><dd><code>0.5 uM</code> &middot; <code>temperature 0.7</code> &middot; <code>seed 42</code></dd></div>"
        "<div class=\"spec-row\"><dt>Runtime</dt><dd><code>Q6_K GGUF</code> served locally through <code>llama.cpp</code> on a private server</dd></div>"
        "</dl>"
        "</div>"
        "</section>"
        "<section class=\"section\">"
        "<div class=\"panel\">"
        "<h2>Validation gate</h2>"
        "<p>Before unattended screening started, the local quantized build had to reproduce two published example tasks "
        "and match the model run in Google's reference software stack on the original weights, gene sign by gene sign.</p>"
        "<div class=\"validation-grid\">"
        "<div class=\"val-card\">"
        "<div class=\"metric-label\">Benchmark 01 &middot; Small Molecule</div>"
        "<div class=\"val-score\">148 / 148</div>"
        "<p><strong>Panobinostat</strong> &mdash; exact sign agreement across all 148 shared genes with the reference stack.</p>"
        "</div>"
        "<div class=\"val-card\">"
        "<div class=\"metric-label\">Benchmark 02 &middot; Genetic Perturbation</div>"
        "<div class=\"val-score\">126 / 126</div>"
        "<p><strong>MYC knockdown in K562</strong> &mdash; exact sign agreement across all 126 shared genes with the reference stack.</p>"
        "</div>"
        "</div>"
        "</div>"
        "</section>"
        "<section class=\"section\">"
        "<div class=\"panel\">"
        "<h2>Limits &amp; research boundaries</h2>"
        "<ul class=\"limits-list\">"
        "<li>Predictions come from a single computational model, evaluated in a single cell line (A549), at a single concentration (0.5 uM).</li>"
        "<li>Outputs rank hypotheses for subsequent laboratory validation and computational follow-up.</li>"
        "<li>They are not experimental measurements, not evidence of clinical efficacy, and not medical advice.</li>"
        "</ul>"
        "</div>"
        "</section>"
        "<section class=\"section\">"
        "<div class=\"panel\">"
        "<h2>Primary sources</h2>"
        "<p>External references point exclusively to the original model and dataset publishers.</p>"
        "<div class=\"sources-grid\">"
        "<a class=\"source-card\" href=\"https://huggingface.co/google/cellgemma-e4b\" target=\"_blank\" rel=\"noopener noreferrer\">"
        "<span class=\"source-title\">CellGemma Model Card (Google DeepMind)</span>"
        "<span class=\"source-id\">huggingface.co/google/cellgemma-e4b</span>"
        "</a>"
        "<a class=\"source-card\" href=\"https://huggingface.co/datasets/tahoebio/Tahoe-100M\" target=\"_blank\" rel=\"noopener noreferrer\">"
        "<span class=\"source-title\">Tahoe-100M Dataset (Tahoe Bio)</span>"
        "<span class=\"source-id\">huggingface.co/datasets/tahoebio/Tahoe-100M</span>"
        "</a>"
        "</div>"
        "</div>"
        "</section>"
    )


def build_site(mirror, outdir, total_compounds=TOTAL_COMPOUNDS, stamp=None):
    os.makedirs(outdir, exist_ok=True)
    records = load_results(mirror)
    resolved_stamp = stamp or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    outputs = {
        "index.html": page(
            "Home",
            "Mitosis Mischief virtual drug screen running CellGemma against A549 lung cancer cells.",
            "index.html",
            index_body(records, resolved_stamp, total_compounds),
        ),
        "results.html": page(
            "Results",
            "Searchable, sortable predicted residual gene responses from the A549 in silico compound screen.",
            "results.html",
            results_body(records, resolved_stamp, total_compounds),
        ),
        "method.html": page(
            "Method",
            "Model configuration, pre-screen validation gate, and research limitations for Mitosis Mischief.",
            "method.html",
            method_body(),
        ),
        "style.css": CSS,
    }
    for name, content in outputs.items():
        with open(os.path.join(outdir, name), "w", encoding="utf-8") as handle:
            handle.write(content)
    return len(outputs), len(records)


def parse_args(argv):
    parser = argparse.ArgumentParser(prog="build_site.py")
    parser.add_argument("mirror")
    parser.add_argument("outdir")
    parser.add_argument("--total-compounds", type=int, default=TOTAL_COMPOUNDS)
    parser.add_argument("--timestamp", default=None)
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    file_count, record_count = build_site(
        args.mirror,
        args.outdir,
        total_compounds=args.total_compounds,
        stamp=args.timestamp,
    )
    print("wrote", file_count, "files for", record_count, "results")


if __name__ == "__main__":
    main()
