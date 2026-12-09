const state = {
  backendOnline: false,
  localProjects: [],
  githubRepos: [],
  catalog92: [],
  filter: "all",
  query: "",
  activeItem: null,
  modalCache: { output: "", spec: "", plan: "" },
  activeTab: "output",
};

const rowsContainer = document.getElementById("rowsContainer");
const searchInput = document.getElementById("searchInput");
const modeBadge = document.getElementById("modeBadge");
const keyBadge = document.getElementById("keyBadge");
const toolModal = document.getElementById("toolModal");

function setModalStatus(msg, kind = "") {
  const box = document.getElementById("modalStatus");
  box.textContent = msg;
  box.className = `status-banner ${kind}`.trim();
}

function renderModalTab() {
  const out = document.getElementById("modalOutput");
  out.textContent = state.modalCache[state.activeTab] || "(Sem conteúdo carregado nesta aba)";
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === state.activeTab);
  });
}

async function apiJson(url, options = {}) {
  const resp = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await resp.json();
  if (!resp.ok) throw new Error(data.detail || "Falha na operação");
  return data;
}

async function loadAllData(refreshGithub = false) {
  try {
    const data = await apiJson(`/api/hub/projects?refresh_github=${refreshGithub}`);
    state.backendOnline = true;
    state.localProjects = data.local_projects || [];
    state.githubRepos = data.github_repos || [];
    state.catalog92 = data.catalog_92 || [];
    modeBadge.textContent = "Penta-Spec Live (1-Clique)";
    modeBadge.className = "pill pill-emerald";
    keyBadge.textContent = data.gemini_key_configured ? "GEMINI_API_KEY ativa" : "Modo Estático/Offline";
    keyBadge.className = data.gemini_key_configured ? "pill pill-info" : "pill pill-amber";
  } catch {
    state.backendOnline = false;
    modeBadge.textContent = "Modo Catálogo Estático";
    modeBadge.className = "pill pill-amber";
    keyBadge.textContent = "Rode python server.py p/ 1-Clique";
    const [catResp, ghResp] = await Promise.all([
      fetch("data/catalog_92.json").then((r) => (r.ok ? r.json() : [])),
      fetch("data/github_repos.json").then((r) => (r.ok ? r.json() : [])),
    ]);
    state.catalog92 = catResp;
    state.githubRepos = ghResp;
  }

  document.getElementById("statLocal").textContent = String(state.localProjects.length);
  document.getElementById("statGithub").textContent = String(state.githubRepos.length);
  document.getElementById("statCatalog").textContent = String(state.catalog92.length);
  renderRows();
}

function matchesQuery(text) {
  if (!state.query) return true;
  return text.toLowerCase().includes(state.query);
}

function buildCard({ title, description, badges, bannerClass, payload }) {
  const card = document.createElement("article");
  card.className = "project-card";
  card.innerHTML = `
    <div class="card-banner ${bannerClass || ""}"></div>
    <h3>${title}</h3>
    <p>${description}</p>
    <div class="card-meta">${badges.join("")}</div>
  `;
  card.addEventListener("click", () => openModal(payload));
  return card;
}

function renderRow(title, subtitle, cards) {
  if (cards.length === 0) return;
  const section = document.createElement("section");
  section.className = "netflix-row";
  section.innerHTML = `
    <div class="row-head">
      <h2>${title}</h2>
      <span>${subtitle} (${cards.length})</span>
    </div>
    <div class="carousel"></div>
  `;
  const carousel = section.querySelector(".carousel");
  cards.forEach((c) => carousel.appendChild(c));
  rowsContainer.appendChild(section);
}

function renderRows() {
  rowsContainer.innerHTML = "";
  const f = state.filter;

  if (f === "all" || f === "pillars") {
    const pillarCards = state.localProjects
      .filter((p) => p.pillar && matchesQuery(`${p.name} ${p.layer || ""} ${p.role || ""} ${p.stack} ${p.path}`))
      .map((p) =>
        buildCard({
          title: p.name,
          description: p.role || `Caminho local: ${p.path}`,
          bannerClass: p.layer_code === "runtime-ai" ? "lvl-4" : p.layer_code === "product" ? "lvl-3" : "lvl-2",
          badges: [
            `<span class="pill pill-purple">${p.layer || "Pilar"}</span>`,
            `<span class="pill pill-info">${p.stack}</span>`,
            p.has_spec ? `<span class="pill pill-emerald">SPEC</span>` : "",
          ],
          payload: {
            kind: "local",
            title: p.name,
            target: p.path,
            description: `${p.role || ""}\n\nCamada: ${p.layer || "Pilar"}\nCaminho: ${p.path}`,
            badges: [p.layer || "Pilar", p.stack, p.has_spec ? "PROJECT_SPEC.md" : "Sem SPEC"],
          },
        }),
      );
    renderRow("Os 4 Pilares Oficiais (Arquitetura Separada)", "PentaIA Runtime · Hemera Produto · AI Agent CLI · IO Hub", pillarCards);
  }

  if (f === "all" || f === "local") {
    const cards = state.localProjects
      .filter((p) => !p.pillar && matchesQuery(`${p.name} ${p.stack} ${p.path}`))
      .map((p) =>
        buildCard({
          title: p.name,
          description: `Caminho local: ${p.path}`,
          bannerClass: p.featured ? "lvl-3" : "lvl-2",
          badges: [
            `<span class="pill pill-info">${p.stack}</span>`,
            p.has_spec ? `<span class="pill pill-emerald">SPEC</span>` : "",
            p.has_plan ? `<span class="pill pill-amber">MVP_PLAN</span>` : "",
          ],
          payload: {
            kind: "local",
            title: p.name,
            target: p.path,
            description: `Repositório local pronto para varredura IRIS, planejamento ZIOS, construção cirúrgica, ATENA QA, CHRONOS Doctor e auditoria Heimdall.`,
            badges: [p.stack, p.has_spec ? "PROJECT_SPEC.md" : "Sem SPEC ainda"],
          },
        }),
      );
    renderRow("Demais Projetos Locais na Máquina", "VSCODE · MultiVerso IO", cards);
  }

  if (f === "all" || f === "github") {
    const cards = state.githubRepos
      .filter((r) => matchesQuery(`${r.name} ${r.language} ${r.description}`))
      .map((r) =>
        buildCard({
          title: r.name,
          description: r.description,
          bannerClass: "lvl-2",
          badges: [
            `<span class="pill pill-purple">${r.language}</span>`,
            `<span class="pill pill-neutral">GitHub · ianofc</span>`,
          ],
          payload: {
            kind: "github",
            title: r.full_name,
            target: r.html_url,
            description: `${r.description}\n\nURL SSH: ${r.ssh_url}`,
            badges: [r.language, "GitHub API Scan"],
          },
        }),
      );
    renderRow("Repositórios GitHub (ianofc)", "Escaneáveis em 1 clique via API REST", cards);
  }

  const levelSections = [
    { level: 4, filterKey: "level-4", title: "Nível 4 · Especialista — Ecossistemas, IA, IoT & Jogos", sub: "Arquitetura sistêmica & tempo real" },
    { level: 3, filterKey: "level-3", title: "Nível 3 · Avançado — SaaS, Multi-Módulo & Simulações", sub: "Sistemas comerciais completos" },
    { level: 2, filterKey: "level-2", title: "Nível 2 · Intermediário — Aplicações CRUD, APIs & Gestão", sub: "Banco relacional & fluxos de negócio" },
    { level: 1, filterKey: "level-1", title: "Nível 1 · Iniciante — Fundamentos & Micro-Utilitários", sub: "Entregas rápidas de alto foco" },
  ];

  for (const sec of levelSections) {
    if (f !== "all" && f !== sec.filterKey) continue;
    const cards = state.catalog92
      .filter((p) => p.level === sec.level)
      .filter((p) => matchesQuery(`#${p.id} ${p.title} ${p.category} ${p.stack} ${p.description} ${p.repo_hint || ""}`))
      .map((p) => {
        const matchedLocal = state.localProjects.find(
          (lp) => p.repo_hint && p.repo_hint.toLowerCase().includes(lp.name.toLowerCase()),
        );
        return buildCard({
          title: `#${p.id}. ${p.title}`,
          description: p.description,
          bannerClass: `lvl-${p.level}`,
          badges: [
            `<span class="pill pill-info">Nível ${p.level}</span>`,
            `<span class="pill pill-neutral">${p.category}</span>`,
            matchedLocal ? `<span class="pill pill-emerald">Local Vinculado</span>` : "",
          ],
          payload: {
            kind: matchedLocal ? "local" : "catalog",
            title: `#${p.id}. ${p.title}`,
            target: matchedLocal ? matchedLocal.path : `Planejado · ${p.stack}`,
            description: `${p.description}\n\nStack sugerida: ${p.stack}${p.repo_hint ? `\nCorrelato no workspace: ${p.repo_hint}` : ""}`,
            badges: [`Nível ${p.level}`, p.category, p.stack],
          },
        });
      });
    renderRow(sec.title, sec.sub, cards);
  }
}

async function openModal(item) {
  state.activeItem = item;
  state.modalCache = { output: "(Pronto para executar ferramentas Penta-Spec)", spec: "", plan: "" };
  state.activeTab = "output";

  document.getElementById("modalTitle").textContent = item.title;
  document.getElementById("modalTarget").textContent = item.target;
  document.getElementById("modalDescription").textContent = item.description;
  document.getElementById("modalBadges").innerHTML = item.badges
    .filter(Boolean)
    .map((b) => `<span class="pill pill-info">${b}</span>`)
    .join("");

  toolModal.classList.remove("hidden");
  setModalStatus("Pronto. Escolha qualquer ferramenta Penta-Spec abaixo.");
  renderModalTab();

  if (state.backendOnline && item.kind === "local") {
    try {
      const info = await apiJson(`/api/hub/inspect?target=${encodeURIComponent(item.target)}`);
      state.modalCache.spec = info.spec_content || "(PROJECT_SPEC.md ainda não gerado — clique em IRIS Scan)";
      state.modalCache.plan = info.plan_content || "(MVP_PLAN.md ainda não gerado — informe uma meta e clique em ZIOS Plan)";
      state.modalCache.output = JSON.stringify(
        { project: info.project, stack: info.stack, has_spec: info.has_spec, tasks: info.tasks, backups: info.backups },
        null,
        2,
      );
      renderModalTab();
    } catch (err) {
      setModalStatus(err.message, "err");
    }
  }
}

async function executeAction(label, fn) {
  if (!state.backendOnline) {
    setModalStatus("Inicie o servidor local do IO Hub (python server.py) para executar ações 1-clique.", "err");
    return;
  }
  setModalStatus(`Executando ${label}...`);
  try {
    await fn();
  } catch (err) {
    setModalStatus(err.message, "err");
  }
}

document.getElementById("btnScan").addEventListener("click", () =>
  executeAction("IRIS Scan", async () => {
    const target = state.activeItem?.target;
    if (!target || target.startsWith("Planejado")) {
      throw new Error("Este item do catálogo ainda não possui pasta local ou URL GitHub vinculada.");
    }
    const data = await apiJson("/api/hub/scan", { method: "POST", body: JSON.stringify({ target }) });
    state.modalCache.spec = data.spec_content;
    state.modalCache.output = `PROJECT_SPEC.md salvo em: ${data.output_path}`;
    state.activeTab = "spec";
    renderModalTab();
    setModalStatus(`IRIS Scan concluído! Salvo em ${data.output_path}`, "ok");
  }),
);

document.getElementById("btnPlan").addEventListener("click", () =>
  executeAction("ZIOS Plan", async () => {
    const goal = document.getElementById("planGoalInput").value.trim();
    if (!goal) throw new Error("Digite a meta em 1 frase antes de acionar o ZIOS.");
    const data = await apiJson("/api/hub/plan", {
      method: "POST",
      body: JSON.stringify({ project: state.activeItem.target, goal }),
    });
    state.modalCache.plan = data.plan_content;
    state.activeTab = "plan";
    renderModalTab();
    setModalStatus(`MVP_PLAN.md gerado com ${data.tasks.length} tarefa(s)!`, "ok");
  }),
);

document.getElementById("btnRun").addEventListener("click", () =>
  executeAction("Construtor + Heimdall Auto-Fix", async () => {
    const task = Number(document.getElementById("runTaskInput").value) || 1;
    const max_retries = Number(document.getElementById("runRetriesInput").value) || 2;
    const data = await apiJson("/api/hub/run", {
      method: "POST",
      body: JSON.stringify({ project: state.activeItem.target, task, max_retries }),
    });
    state.modalCache.output = JSON.stringify(data, null, 2);
    state.activeTab = "output";
    renderModalTab();
    setModalStatus(
      data.passed ? `Tarefa ${task} APROVADA pelo Heimdall!` : `Tarefa ${task} reprovada (rollback: ${data.rolled_back}).`,
      data.passed ? "ok" : "err",
    );
  }),
);

document.getElementById("btnAudit").addEventListener("click", () =>
  executeAction("Auditoria Estática Heimdall", async () => {
    const data = await apiJson("/api/hub/audit", {
      method: "POST",
      body: JSON.stringify({ project: state.activeItem.target }),
    });
    state.modalCache.output = JSON.stringify(data, null, 2);
    state.activeTab = "output";
    renderModalTab();
    setModalStatus(
      `Heimdall auditou ${data.files_checked} arquivo(s): ${data.violations_count} violação(ões).`,
      data.passed ? "ok" : "err",
    );
  }),
);

document.getElementById("btnRollback").addEventListener("click", () =>
  executeAction("Rollback Heimdall", async () => {
    const task = Number(document.getElementById("runTaskInput").value) || 1;
    const data = await apiJson("/api/hub/rollback", {
      method: "POST",
      body: JSON.stringify({ project: state.activeItem.target, task }),
    });
    state.modalCache.output = JSON.stringify(data, null, 2);
    state.activeTab = "output";
    renderModalTab();
    setModalStatus(`Rollback concluído: ${data.restored.length} restaurado(s), ${data.removed.length} removido(s).`, "ok");
  }),
);

document.getElementById("btnDoctor").addEventListener("click", () =>
  executeAction("CHRONOS Doctor", async () => {
    const data = await apiJson("/api/hub/doctor", {
      method: "POST",
      body: JSON.stringify({ project: state.activeItem.target }),
    });
    state.modalCache.output = JSON.stringify(data, null, 2);
    state.activeTab = "output";
    renderModalTab();
    setModalStatus(
      `CHRONOS Doctor: Score ${data.health_score}/100 · ${data.critical_count} crítico(s), ${data.warning_count} aviso(s).`,
      data.critical_count === 0 ? "ok" : "err",
    );
  }),
);

document.getElementById("btnQa").addEventListener("click", () =>
  executeAction("ATENA QA", async () => {
    const data = await apiJson("/api/hub/qa", {
      method: "POST",
      body: JSON.stringify({ project: state.activeItem.target }),
    });
    state.modalCache.output = JSON.stringify(data, null, 2);
    state.activeTab = "output";
    renderModalTab();
    setModalStatus(data.summary || `ATENA QA: cobertura ${data.coverage_ratio_pct}%.`, "ok");
  }),
);

document.getElementById("btnMemory").addEventListener("click", () =>
  executeAction("MNEMOS Memória", async () => {
    const data = await apiJson(`/api/hub/memory?project=${encodeURIComponent(state.activeItem.target)}`);
    state.modalCache.output = JSON.stringify(data, null, 2);
    state.activeTab = "output";
    renderModalTab();
    setModalStatus(`MNEMOS: ${(data.notes || []).length} decisão(ões)/lição(ões) registrada(s).`, "ok");
  }),
);

document.getElementById("closeModalBtn").addEventListener("click", () => toolModal.classList.add("hidden"));
toolModal.addEventListener("click", (e) => {
  if (e.target === toolModal) toolModal.classList.add("hidden");
});

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.activeTab = btn.dataset.tab;
    renderModalTab();
  });
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    state.filter = chip.dataset.filter;
    renderRows();
  });
});

searchInput.addEventListener("input", (e) => {
  state.query = e.target.value.trim().toLowerCase();
  renderRows();
});

document.getElementById("refreshBtn").addEventListener("click", () => loadAllData(true));

document.getElementById("heroOpenHemera").addEventListener("click", () => {
  const hemera = state.localProjects.find((p) => p.layer_code === "product") || state.localProjects[0];
  if (hemera) {
    openModal({
      kind: "local",
      title: hemera.name,
      target: hemera.path,
      description: hemera.role || "Ecossistema Educacional Hemera OS (Fases 1–7 · 100% Node.js/TypeScript + Aurora Glass).",
      badges: [hemera.layer || "Runtime · Produto", hemera.stack, "PROJECT_SPEC.md"],
    });
  }
});

document.getElementById("heroAuditHemera").addEventListener("click", async () => {
  const hemera = state.localProjects.find((p) => p.layer_code === "product") || state.localProjects[0];
  if (!hemera) return;
  await openModal({
    kind: "local",
    title: hemera.name,
    target: hemera.path,
    description: "Executando Auditoria Estática Heimdall no Hemera OS...",
    badges: [hemera.layer || "Runtime · Produto", hemera.stack, "Heimdall 1-Clique"],
  });
  document.getElementById("btnAudit").click();
});

loadAllData(false);
