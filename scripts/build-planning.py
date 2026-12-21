# build-planning.py
"""
Genera docs/planning.html con el diagrama de Gantt interactivo del SAT (1.1 a 6.2)
conectado en vivo con los Milestones e Issues reales de GitHub.

Uso:
    python scripts/build-planning.py
"""
import glob
import html
import json
import os
import re
import sys
from datetime import datetime
import requests

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*_args, **_kwargs):
        return False

script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(script_dir, ".."))
load_dotenv(os.path.join(project_root, ".env"))

TOKEN = os.getenv("GITHUB_TOKEN")
REPO_OWNER = os.getenv("GITHUB_OWNER")
REPO_NAME = os.getenv("GITHUB_REPO")

if (not REPO_OWNER or not REPO_NAME) and os.getenv("GITHUB_REPOSITORY"):
    parts = os.getenv("GITHUB_REPOSITORY").split("/", 1)
    if len(parts) == 2:
        REPO_OWNER = REPO_OWNER or parts[0]
        REPO_NAME = REPO_NAME or parts[1]

if not all([TOKEN, REPO_OWNER, REPO_NAME]):
    print("❌ Error: Faltan GITHUB_TOKEN, GITHUB_OWNER/GITHUB_REPO o GITHUB_REPOSITORY")
    sys.exit(1)

SAT_DRIVE_DOC_URL = "https://docs.google.com/document/d/1d3bFVIZ1xIuHo6W6WiP6F3gHLOHAh6IrZ04w51kSul0/edit"
PI_DRIVE_FOLDER_URL = "https://drive.google.com/drive/folders/1mX8gSeTQVnHGIZKC2BCbzNo5IP_uauzk"

HEADERS = {
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github+json",
}
BASE_URL = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}"
OUTPUT_PATH = os.path.join(project_root, "docs", "planning.html")

# 21 columnas exactas según docs/memoria/sat/Planning.xlsx
GANTT_COLUMNS = [
    ("M1", "Mes"),
    ("M2", "S1"), ("M2", "S2"), ("M2", "S3"), ("M2", "S4"),
    ("M3", "S1"), ("M3", "S2"), ("M3", "S3"), ("M3", "S4"),
    ("M4", "S1"), ("M4", "S2"), ("M4", "S3"), ("M4", "S4"),
    ("M5", "S1"), ("M5", "S2"), ("M5", "S3"), ("M5", "S4"),
    ("M6", "S1"), ("M6", "S2"), ("M6", "S3"), ("M6", "S4"),
]

# Filas exactas de Planning.xlsx: (codigo, nombre, etapa_label, indices_de_columnas_activas)
# Índices: M1=0, M2 S1..S4=1..4, M3 S1..S4=5..8, M4 S1..S4=9..12, M5 S1..S4=13..16, M6 S1..S4=17..20
PLANNING_ROWS = [
    ("1.1", "Límites SOA y Topologías", "1-soa", [0]),
    ("2.1", "Cálculo y selección componentes", "2-hardware", [1, 2, 3]),
    ("2.2", "Esquemático (Control/Potencia)", "2-hardware", [2, 3, 4]),
    ("2.3", "Simulación de circuitos", "2-hardware", [4, 5]),
    ("2.4", "Diseño de los PCBs", "2-hardware", [5, 6, 7]),
    ("3.1", "Lógica y programación PIC", "3-firmware", [5, 6, 9, 10]),
    ("3.2", "Lógica y programación CPLD", "3-firmware", [5, 9, 10]),
    ("3.3", "Desarrollo de comunicación UART - PC", "3-firmware", [10, 11, 12]),
    ("4.1", "Fabricación de PCBs y acopio", "4-fabricacion", [13, 14]),
    ("4.2", "Montaje y ensamble", "4-fabricacion", [15, 16]),
    ("5.1", "Testeo eléctrico individual", "5-pruebas", [17, 18]),
    ("5.2", "Ensayo Carga/Descarga", "5-pruebas", [17, 18, 19]),
    ("6.1", "Memoria y documentación inicial", "6-documentacion", [0, 1, 2]),
    ("6.2", "Ajustes del informe final", "6-documentacion", [13, 14, 15, 16, 17, 18, 19, 20]),
]

STAGE_META = {
    "1-soa": ("Etapa 1 · SOA", "#38bdf8"),
    "2-hardware": ("Etapa 2 · Hardware", "#4ade80"),
    "3-firmware": ("Etapa 3 · Firmware", "#a78bfa"),
    "4-fabricacion": ("Etapa 4 · Fabricación", "#fb923c"),
    "5-pruebas": ("Etapa 5 · Pruebas", "#facc15"),
    "6-documentacion": ("Etapa 6 · Documentación", "#60a5fa"),
}


def fetch_all(endpoint, params=None):
    items = []
    page = 1
    while True:
        q = {"per_page": 100, "page": page}
        if params:
            q.update(params)
        resp = requests.get(f"{BASE_URL}/{endpoint}", headers=HEADERS, params=q)
        resp.raise_for_status()
        batch = resp.json()
        if not batch:
            break
        items.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return items


def extract_planning_code(issue):
    title = issue.get("title") or ""
    m = re.match(r"^\s*\[(\d+\.\d+)\]", title)
    if m:
        return m.group(1)
    body = issue.get("body") or ""
    m2 = re.search(r"Tarea de planning:\*?\*?\s*(\d+\.\d+)", body)
    if m2:
        return m2.group(1)
    return None


def extract_summary(body):
    if not body:
        return ""
    lines = [ln.strip() for ln in body.splitlines()]
    clean = [
        ln for ln in lines
        if ln and not ln.startswith("**Tarea de planning:") and not ln.startswith("**Gantt:")
    ]
    text = " ".join(clean)
    return (text[:180] + "…") if len(text) > 180 else text


def detect_latest_sat_pdf():
    sat_dir = os.path.join(project_root, "docs", "memoria", "sat")
    candidates = sorted(glob.glob(os.path.join(sat_dir, "Wayar_SAT-*.pdf")))
    if not candidates:
        return "./memoria/sat/Wayar_SAT-V1.2.pdf", "SAT PDF"
    filename = os.path.basename(candidates[-1])
    m = re.search(r"Wayar_SAT-(.+)\.pdf$", filename)
    label = f"SAT {m.group(1)} (PDF)" if m else filename
    return f"./memoria/sat/{filename}", label


def build_payload():
    milestones_raw = fetch_all("milestones", {"state": "all"})
    issues_raw = [
        i for i in fetch_all("issues", {"state": "all"})
        if "pull_request" not in i and i.get("state_reason") != "not_planned"
    ]

    milestones = []
    for ms in sorted(milestones_raw, key=lambda m: m["number"]):
        due = (ms.get("due_on") or "")[:10]
        milestones.append({
            "number": ms["number"],
            "code": f"M{ms['number']}",
            "title": ms["title"],
            "description": ms.get("description") or "",
            "due": due,
            "state": ms["state"],
            "url": ms["html_url"],
            "open": 0,
            "closed": 0,
        })
    ms_by_num = {m["number"]: m for m in milestones}

    rows_map = {code: [] for code, _, _, _ in PLANNING_ROWS}
    unmapped = []

    for iss in sorted(issues_raw, key=lambda x: x["number"]):
        ms_num = iss["milestone"]["number"] if iss.get("milestone") else None
        if ms_num in ms_by_num:
            if iss["state"] == "closed":
                ms_by_num[ms_num]["closed"] += 1
            else:
                ms_by_num[ms_num]["open"] += 1

        code = extract_planning_code(iss)
        entry = {
            "number": iss["number"],
            "title": iss["title"],
            "state": iss["state"],
            "url": iss["html_url"],
            "milestone": f"M{ms_num}" if ms_num else None,
            "labels": [lb["name"] for lb in iss.get("labels", []) if lb["name"] != "task"],
            "summary": extract_summary(iss.get("body")),
        }
        if code in rows_map:
            rows_map[code].append(entry)
        else:
            unmapped.append(entry)

    rows = []
    for code, name, stage, cols in PLANNING_ROWS:
        stage_label, stage_color = STAGE_META[stage]
        row_issues = rows_map[code]
        rows.append({
            "code": code,
            "name": name,
            "stage": stage,
            "stageLabel": stage_label,
            "stageColor": stage_color,
            "cols": cols,
            "issues": row_issues,
        })

    total = len(issues_raw)
    closed = sum(1 for i in issues_raw if i["state"] == "closed")

    sat_pdf_href, sat_pdf_label = detect_latest_sat_pdf()
    return {
        "repo": f"{REPO_OWNER}/{REPO_NAME}",
        "repoUrl": f"https://github.com/{REPO_OWNER}/{REPO_NAME}",
        "satPdfHref": sat_pdf_href,
        "satPdfLabel": sat_pdf_label,
        "satDriveUrl": SAT_DRIVE_DOC_URL,
        "piDriveUrl": PI_DRIVE_FOLDER_URL,
        "generatedAt": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "stats": {"total": total, "closed": closed, "open": total - closed},
        "columns": GANTT_COLUMNS,
        "milestones": milestones,
        "stages": [
            {"id": k, "label": v[0], "color": v[1]} for k, v in STAGE_META.items()
        ],
        "rows": rows,
        "unmapped": unmapped,
    }


def render_html(payload):
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    repo_escaped = html.escape(payload["repo"])
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Planning &amp; Gantt — {repo_escaped}</title>
  <style>
    :root {{
      --bg: #0b1120;
      --surface: #111827;
      --surface-2: #1e293b;
      --border: #263247;
      --text: #e2e8f0;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --ok: #22c55e;
      --open: #f59e0b;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.45;
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .wrap {{ max-width: 1440px; margin: 0 auto; padding: 24px 20px 48px; }}
    header {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end;
      gap: 16px; border-bottom: 1px solid var(--border); padding-bottom: 18px; margin-bottom: 22px;
    }}
    h1 {{ margin: 0; font-size: 1.55rem; letter-spacing: -0.02em; }}
    .subtitle {{ color: var(--muted); font-size: 0.9rem; margin-top: 4px; }}
    .top-links {{ display: flex; flex-wrap: wrap; gap: 10px; font-size: 0.85rem; }}
    .pill-link {{
      background: var(--surface-2); border: 1px solid var(--border); color: var(--text);
      padding: 6px 12px; border-radius: 999px; transition: border-color .15s;
    }}
    .pill-link:hover {{ border-color: var(--accent); text-decoration: none; }}

    .kpis {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 12px; margin-bottom: 22px;
    }}
    .kpi {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
      padding: 14px 16px;
    }}
    .kpi-label {{ color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: .04em; }}
    .kpi-val {{ font-size: 1.65rem; font-weight: 700; margin-top: 4px; }}
    .bar {{ height: 7px; background: var(--surface-2); border-radius: 999px; overflow: hidden; margin-top: 8px; }}
    .bar > span {{ display: block; height: 100%; background: linear-gradient(90deg, #38bdf8, #22c55e); }}

    .milestones {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(205px, 1fr));
      gap: 10px; margin-bottom: 22px;
    }}
    .ms-card {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      padding: 12px 14px; cursor: pointer; transition: border-color .15s, transform .15s;
    }}
    .ms-card:hover {{ border-color: var(--accent); transform: translateY(-1px); }}
    .ms-card.active {{ border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent) inset; }}
    .ms-head {{ display: flex; justify-content: space-between; align-items: center; font-size: 0.82rem; }}
    .ms-code {{ font-weight: 700; color: var(--accent); }}
    .ms-due {{ color: var(--muted); font-size: 0.75rem; }}
    .ms-title {{ font-size: 0.85rem; margin: 6px 0 8px; font-weight: 600; }}
    .ms-meta {{ display: flex; justify-content: space-between; font-size: 0.76rem; color: var(--muted); }}

    .toolbar {{
      display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
      background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
      padding: 10px 14px; margin-bottom: 16px;
    }}
    .toolbar input, .toolbar select, .toolbar button {{
      background: var(--surface-2); color: var(--text); border: 1px solid var(--border);
      border-radius: 8px; padding: 7px 10px; font-size: 0.85rem;
    }}
    .toolbar input {{ flex: 1 1 220px; }}
    .toolbar button {{ cursor: pointer; }}
    .toolbar button:hover {{ border-color: var(--accent); }}

    .gantt-box {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
      overflow-x: auto;
    }}
    table.gantt {{ width: 100%; border-collapse: collapse; min-width: 980px; }}
    table.gantt th, table.gantt td {{
      border-bottom: 1px solid var(--border);
      border-right: 1px solid rgba(38, 50, 71, 0.55);
      padding: 8px 6px;
      font-size: 0.82rem;
    }}
    table.gantt thead th {{
      background: #0f172a; color: var(--muted); font-weight: 600; text-align: center;
      position: sticky; top: 0; z-index: 2;
    }}
    table.gantt th.task-col {{ text-align: left; padding-left: 14px; min-width: 320px; }}
    table.gantt th.prog-col {{ min-width: 78px; }}
    tr.task-row {{ cursor: pointer; transition: background .12s; }}
    tr.task-row:hover {{ background: rgba(56, 189, 248, 0.07); }}
    .task-cell {{ display: flex; align-items: center; gap: 8px; padding-left: 6px; }}
    .chev {{ display: inline-block; width: 14px; color: var(--muted); transition: transform .15s; }}
    tr.task-row.expanded .chev {{ transform: rotate(90deg); color: var(--accent); }}
    .code-badge {{
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.75rem; font-weight: 700; padding: 2px 6px; border-radius: 6px;
      color: #0b1120; flex-shrink: 0;
    }}
    .prog-pill {{
      font-size: 0.75rem; font-weight: 600; padding: 2px 8px; border-radius: 999px;
      background: var(--surface-2); color: var(--text); white-space: nowrap;
    }}
    .prog-pill.done {{ background: rgba(34, 197, 94, 0.18); color: #4ade80; }}
    td.week-cell {{ width: 32px; padding: 4px 3px; text-align: center; }}
    .week-fill {{
      height: 18px; border-radius: 4px; opacity: 0.88;
    }}

    tr.detail-row {{ display: none; background: #0d1526; }}
    tr.detail-row.open {{ display: table-row; }}
    .detail-wrap {{ padding: 12px 18px 16px 38px; }}
    .issue-list {{ display: grid; gap: 8px; }}
    .issue-item {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-start; gap: 8px;
      background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
      padding: 10px 12px;
    }}
    .issue-main {{ flex: 1 1 460px; }}
    .issue-title-row {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
    .dot {{ width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; }}
    .dot.open {{ background: var(--open); }}
    .dot.closed {{ background: var(--ok); }}
    .issue-num {{ color: var(--muted); font-family: ui-monospace, monospace; font-size: 0.8rem; }}
    .issue-title {{ font-weight: 600; color: var(--text); }}
    .issue-title.closed {{ text-decoration: line-through; color: var(--muted); }}
    .issue-desc {{ color: var(--muted); font-size: 0.78rem; margin-top: 4px; }}
    .issue-tags {{ display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }}
    .tag {{
      font-size: 0.72rem; padding: 2px 7px; border-radius: 999px;
      background: var(--surface-2); border: 1px solid var(--border); color: var(--muted);
    }}
    .tag.ms {{ color: var(--accent); border-color: rgba(56, 189, 248, 0.35); }}
    .tag.closed {{ color: #4ade80; border-color: rgba(74, 222, 128, 0.35); }}
    .empty {{ color: var(--muted); font-style: italic; font-size: 0.82rem; }}
    footer {{
      margin-top: 20px; color: var(--muted); font-size: 0.78rem;
      display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>BMS Li-Ion PI — Planning &amp; Seguimiento de Issues</h1>
        <div class="subtitle">
          Gantt alineado a <code>docs/memoria/sat/Planning.xlsx</code> · Sincronizado con GitHub (<code>{repo_escaped}</code>) el <strong id="gen-at"></strong>
        </div>
      </div>
      <div class="top-links">
        <a class="pill-link" id="link-issues" target="_blank" rel="noopener">GitHub Issues ↗</a>
        <a class="pill-link" id="link-milestones" target="_blank" rel="noopener">GitHub Milestones ↗</a>
        <a class="pill-link" id="link-sat-pdf" target="_blank" rel="noopener">SAT PDF ↗</a>
        <a class="pill-link" id="link-sat-drive" target="_blank" rel="noopener">SAT (Google Docs) ↗</a>
        <a class="pill-link" id="link-pi-drive" target="_blank" rel="noopener">Carpeta Drive ↗</a>
        <a class="pill-link" id="link-inv" target="_blank" rel="noopener">Investigación ↗</a>
        <a class="pill-link" id="link-bib" target="_blank" rel="noopener">Bibliografía ↗</a>
      </div>
    </header>

    <section class="kpis" id="kpis"></section>
    <section class="milestones" id="milestones"></section>

    <section class="toolbar">
      <input type="search" id="q" placeholder="Buscar por código (ej. 2.1), título o #issue..." />
      <select id="filter-stage">
        <option value="">Todas las etapas</option>
      </select>
      <select id="filter-state">
        <option value="">Todos los estados</option>
        <option value="open">Solo abiertas</option>
        <option value="closed">Solo cerradas</option>
      </select>
      <button type="button" id="btn-expand">Expandir todo</button>
      <button type="button" id="btn-collapse">Contraer todo</button>
      <button type="button" id="btn-reset">Limpiar filtros</button>
    </section>

    <section class="gantt-box">
      <table class="gantt" id="gantt-table"></table>
    </section>

    <section id="unmapped-box" style="margin-top:18px; display:none;"></section>

    <footer>
      <span>Actualizar este tablero: <code>python scripts/build-planning.py</code></span>
      <span>Hacé clic en cualquier fila del Gantt para ver y abrir sus issues en GitHub.</span>
    </footer>
  </div>

  <script>
    const DATA = {data_json};

    let selectedMilestone = "";
    const expandedRows = new Set();

    document.getElementById("gen-at").textContent = DATA.generatedAt;
    document.getElementById("link-issues").href = DATA.repoUrl + "/issues";
    document.getElementById("link-milestones").href = DATA.repoUrl + "/milestones";
    const satPdfEl = document.getElementById("link-sat-pdf");
    satPdfEl.href = DATA.satPdfHref;
    satPdfEl.textContent = DATA.satPdfLabel + " ↗";
    document.getElementById("link-sat-drive").href = DATA.satDriveUrl;
    document.getElementById("link-pi-drive").href = DATA.piDriveUrl;
    document.getElementById("link-inv").href = DATA.repoUrl + "/tree/main/docs/investigacion";
    document.getElementById("link-bib").href = DATA.repoUrl + "/tree/main/docs/bibliografia";

    const stageSelect = document.getElementById("filter-stage");
    DATA.stages.forEach(s => {{
      const opt = document.createElement("option");
      opt.value = s.id;
      opt.textContent = s.label;
      stageSelect.appendChild(opt);
    }});

    function esc(s) {{
      return String(s ?? "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
    }}

    function renderKpis() {{
      const {{ total, closed, open }} = DATA.stats;
      const pct = total ? Math.round((closed / total) * 100) : 0;
      const nextMs = DATA.milestones.find(m => m.open > 0) || DATA.milestones[0];
      document.getElementById("kpis").innerHTML = `
        <div class="kpi">
          <div class="kpi-label">Avance global</div>
          <div class="kpi-val">${{pct}}%</div>
          <div class="bar"><span style="width:${{pct}}%"></span></div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Issues completadas</div>
          <div class="kpi-val" style="color:var(--ok)">${{closed}} <span style="font-size:1rem;color:var(--muted)">/ ${{total}}</span></div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Issues abiertas</div>
          <div class="kpi-val" style="color:var(--open)">${{open}}</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Milestone activo</div>
          <div class="kpi-val" style="font-size:1.1rem;margin-top:8px">${{nextMs ? esc(nextMs.code + " · vence " + nextMs.due) : "—"}}</div>
        </div>
      `;
    }}

    function renderMilestones() {{
      const box = document.getElementById("milestones");
      box.innerHTML = DATA.milestones.map(m => {{
        const tot = m.open + m.closed;
        const pct = tot ? Math.round((m.closed / tot) * 100) : 0;
        const active = selectedMilestone === m.code ? "active" : "";
        const shortTitle = m.title.replace(/^M\d+\s*[—-]\s*/, "");
        return `
          <div class="ms-card ${{active}}" data-ms="${{m.code}}">
            <div class="ms-head">
              <span class="ms-code">${{esc(m.code)}}</span>
              <span class="ms-due">Vence ${{esc(m.due || "—")}}</span>
            </div>
            <div class="ms-title">${{esc(shortTitle)}}</div>
            <div class="ms-meta">
              <span>${{m.closed}}/${{tot}} cerradas (${{pct}}%)</span>
              <a href="${{esc(m.url)}}" target="_blank" rel="noopener" onclick="event.stopPropagation()">Ver ↗</a>
            </div>
            <div class="bar"><span style="width:${{pct}}%"></span></div>
          </div>
        `;
      }}).join("");

      box.querySelectorAll(".ms-card").forEach(el => {{
        el.addEventListener("click", () => {{
          const code = el.dataset.ms;
          selectedMilestone = selectedMilestone === code ? "" : code;
          renderMilestones();
          renderGantt();
        }});
      }});
    }}

    function filterIssue(iss, q, stateVal) {{
      if (selectedMilestone && iss.milestone !== selectedMilestone) return false;
      if (stateVal && iss.state !== stateVal) return false;
      if (q) {{
        const hay = (`#${{iss.number}} ${{iss.title}} ${{iss.summary}} ${{iss.milestone || ""}}`).toLowerCase();
        if (!hay.includes(q)) return false;
      }}
      return true;
    }}

    function renderGantt() {{
      const q = document.getElementById("q").value.trim().toLowerCase();
      const stageVal = document.getElementById("filter-stage").value;
      const stateVal = document.getElementById("filter-state").value;

      const monthGroups = [
        {{ label: "M1", span: 1 }},
        {{ label: "M2", span: 4 }},
        {{ label: "M3", span: 4 }},
        {{ label: "M4", span: 4 }},
        {{ label: "M5", span: 4 }},
        {{ label: "M6", span: 4 }},
      ];

      let thead = `
        <thead>
          <tr>
            <th class="task-col" rowspan="2">Tarea de Planning (clic para desplegar issues)</th>
            <th class="prog-col" rowspan="2">Avance</th>
            ${{monthGroups.map(g => `<th colspan="${{g.span}}">${{g.label}}</th>`).join("")}}
          </tr>
          <tr>
            ${{DATA.columns.map(c => `<th>${{c[1]}}</th>`).join("")}}
          </tr>
        </thead>
      `;

      let bodyRows = "";
      DATA.rows.forEach(row => {{
        if (stageVal && row.stage !== stageVal) return;
        const filteredIssues = row.issues.filter(i => filterIssue(i, q, stateVal));
        const rowMatchesQuery = !q || (`${{row.code}} ${{row.name}}`).toLowerCase().includes(q);
        if ((selectedMilestone || stateVal) && filteredIssues.length === 0) return;
        if (q && !rowMatchesQuery && filteredIssues.length === 0) return;

        const closedCount = filteredIssues.filter(i => i.state === "closed").length;
        const totCount = filteredIssues.length;
        const doneClass = (totCount > 0 && closedCount === totCount) ? "done" : "";
        const isOpen = expandedRows.has(row.code) || Boolean(q) || Boolean(selectedMilestone);

        const colSet = new Set(row.cols);
        const cells = DATA.columns.map((_, idx) =>
          colSet.has(idx)
            ? `<td class="week-cell"><div class="week-fill" style="background:${{row.stageColor}}"></div></td>`
            : `<td class="week-cell"></td>`
        ).join("");

        bodyRows += `
          <tr class="task-row ${{isOpen ? "expanded" : ""}}" data-code="${{row.code}}">
            <td>
              <div class="task-cell">
                <span class="chev">▶</span>
                <span class="code-badge" style="background:${{row.stageColor}}">${{esc(row.code)}}</span>
                <span>${{esc(row.name)}}</span>
              </div>
            </td>
            <td style="text-align:center"><span class="prog-pill ${{doneClass}}">${{closedCount}}/${{totCount}}</span></td>
            ${{cells}}
          </tr>
          <tr class="detail-row ${{isOpen ? "open" : ""}}" data-detail="${{row.code}}">
            <td colspan="${{2 + DATA.columns.length}}">
              <div class="detail-wrap">
                ${{filteredIssues.length ? `<div class="issue-list">${{filteredIssues.map(iss => `
                  <div class="issue-item">
                    <div class="issue-main">
                      <div class="issue-title-row">
                        <span class="dot ${{iss.state}}"></span>
                        <span class="issue-num">#${{iss.number}}</span>
                        <a class="issue-title ${{iss.state}}" href="${{esc(iss.url)}}" target="_blank" rel="noopener">${{esc(iss.title)}} ↗</a>
                      </div>
                      ${{iss.summary ? `<div class="issue-desc">${{esc(iss.summary)}}</div>` : ""}}
                    </div>
                    <div class="issue-tags">
                      ${{iss.milestone ? `<span class="tag ms">${{esc(iss.milestone)}}</span>` : ""}}
                      ${{iss.labels.map(l => `<span class="tag">${{esc(l)}}</span>`).join("")}}
                      <span class="tag ${{iss.state}}">${{iss.state === "closed" ? "Cerrada" : "Abierta"}}</span>
                    </div>
                  </div>
                `).join("")}}</div>` : `<div class="empty">Sin issues para el filtro actual.</div>`}}
              </div>
            </td>
          </tr>
        `;
      }});

      document.getElementById("gantt-table").innerHTML = thead + `<tbody>${{bodyRows || '<tr><td colspan="23" style="padding:20px;text-align:center" class="empty">No hay tareas que coincidan con el filtro.</td></tr>'}}</tbody>`;

      document.querySelectorAll("tr.task-row").forEach(tr => {{
        tr.addEventListener("click", () => {{
          const code = tr.dataset.code;
          if (expandedRows.has(code)) expandedRows.delete(code);
          else expandedRows.add(code);
          tr.classList.toggle("expanded");
          const det = document.querySelector(`tr.detail-row[data-detail="${{code}}"]`);
          if (det) det.classList.toggle("open");
        }});
      }});
    }}

    document.getElementById("q").addEventListener("input", renderGantt);
    document.getElementById("filter-stage").addEventListener("change", renderGantt);
    document.getElementById("filter-state").addEventListener("change", renderGantt);
    document.getElementById("btn-expand").addEventListener("click", () => {{
      DATA.rows.forEach(r => expandedRows.add(r.code));
      renderGantt();
    }});
    document.getElementById("btn-collapse").addEventListener("click", () => {{
      expandedRows.clear();
      renderGantt();
    }});
    document.getElementById("btn-reset").addEventListener("click", () => {{
      selectedMilestone = "";
      document.getElementById("q").value = "";
      document.getElementById("filter-stage").value = "";
      document.getElementById("filter-state").value = "";
      expandedRows.clear();
      renderMilestones();
      renderGantt();
    }});

    renderKpis();
    renderMilestones();
    renderGantt();
  </script>
</body>
</html>
"""


def main():
    print(f"📡 Consultando milestones e issues de {REPO_OWNER}/{REPO_NAME}...")
    payload = build_payload()
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(render_html(payload))
    s = payload["stats"]
    print(f"✅ Generado {OUTPUT_PATH} ({s['closed']}/{s['total']} cerradas, {s['open']} abiertas)")


if __name__ == "__main__":
    main()
