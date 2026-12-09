#!/usr/bin/env python3
"""
IO Hub — Central de Projetos Estilo Netflix (Aurora Glass Light Mode)
Integra projetos locais (VSCODE/Hemera), repositórios GitHub (ianofc) e o Catálogo dos 92 Projetos
com disparo de 1 clique das ferramentas Penta-Spec (IRIS, ZIOS, Construtor, Heimdall e Rollback).
"""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ORCHESTRATOR_DIR = Path(r"C:\Users\Ian Santos\Desktop\VSCODE\penta-spec-cli")
try:
    import spec_scanner as core
except ImportError:
    if ORCHESTRATOR_DIR.is_dir() and str(ORCHESTRATOR_DIR) not in sys.path:
        sys.path.insert(0, str(ORCHESTRATOR_DIR))
    import spec_scanner as core  # noqa: E402

HUB_DIR = Path(__file__).resolve().parent
DATA_DIR = HUB_DIR / "data"
PENTAIA_DIR = Path(r"C:\Users\Ian Santos\Desktop\VSCODE\MultiVerso IO\pentaia")
HEMERA_DIR = Path(
    r"C:\Users\Ian Santos\Downloads\hemera-react\hemera_workspace-main\hemera_workspace-main"
)

DEFAULT_SCAN_ROOTS = [
    Path(r"C:\Users\Ian Santos\Desktop\VSCODE"),
    Path(r"C:\Users\Ian Santos\Desktop\VSCODE\MultiVerso IO"),
]

ECOSYSTEM_PILLARS: list[dict[str, Any]] = [
    {
        "key": "pentaia",
        "name": "PentaIA (Runtime · IA & Experiência do Usuário)",
        "layer": "Runtime · IA & Experiência",
        "layer_code": "runtime-ai",
        "role": "Cérebro compartilhado (Heimdall, IRIS :8003, TAS :8001, Mercúrio :8004, ZIOS :8002) que aprende com o usuário e delega auto-evolução de código ao AI Agent CLI.",
        "path": PENTAIA_DIR,
    },
    {
        "key": "hemera",
        "name": "Hemera OS (Fases 1–7 · Produto Educacional)",
        "layer": "Runtime · Produto",
        "layer_code": "product",
        "role": "AVA e Gestão Escolar 100% Node/TS + Aurora Glass (Turmas, Chamada, Diário, Horários, Média Ponderada, Carteirinha QR) consumindo a PentaIA via BFF Adapter.",
        "path": HEMERA_DIR,
    },
    {
        "key": "penta-spec-cli",
        "name": "Penta-Spec AI Agent CLI (Motor de Código)",
        "layer": "Build-Time · Código",
        "layer_code": "dev-cli",
        "role": "CLI headless global (penta-spec) com 7 agentes de engenharia (IRIS, ZIOS, Construtor, ATENA, Heimdall v2, MNEMOS, CHRONOS) que constroem e auditam código por você e pela PentaIA.",
        "path": ORCHESTRATOR_DIR,
    },
    {
        "key": "io_hub",
        "name": "IO Hub (Control Plane · Vitrine Netflix)",
        "layer": "Control Plane · Gestão",
        "layer_code": "control-plane",
        "role": "Painel visual único (:8888) para operar os 92 projetos, disparar o AI Agent CLI em 1 clique e acompanhar a saúde e evoluções do ecossistema.",
        "path": HUB_DIR,
    },
]


class ProjectTargetPayload(BaseModel):
    project: str


class ScanPayload(BaseModel):
    target: str = Field(description="Caminho local ou URL GitHub")
    gh_token: str | None = None
    model: str = core.DEFAULT_FAST_MODEL


class PlanPayload(BaseModel):
    project: str
    goal: str
    model: str = core.DEFAULT_FAST_MODEL


class RunPayload(BaseModel):
    project: str
    task: int = 1
    max_retries: int = 2
    test_cmd: str | None = None
    static_only: bool = False
    no_rollback: bool = False


class AuditPayload(BaseModel):
    project: str
    task: int | None = None
    max_files: int = 150


class RollbackPayload(BaseModel):
    project: str
    task: int = 1


def _detect_stack(project_dir: Path) -> str:
    if (project_dir / "Hemera_OS" / "server" / "package.json").exists():
        return "Node.js 22 · React/TS · Supabase/SQLite"
    if (project_dir / "package.json").exists():
        try:
            pkg = json.loads(
                (project_dir / "package.json").read_text(encoding="utf-8", errors="ignore")
            )
            deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
            tags: list[str] = []
            if "react" in deps:
                tags.append("React")
            if "typescript" in deps:
                tags.append("TypeScript")
            if "vite" in deps:
                tags.append("Vite")
            if "@supabase/supabase-js" in deps:
                tags.append("Supabase")
            if "express" in deps:
                tags.append("Express")
            return " · ".join(tags) if tags else "Node.js / JavaScript"
        except Exception:
            return "Node.js"
    if (project_dir / "requirements.txt").exists() or (project_dir / "pyproject.toml").exists():
        return "Python"
    if (project_dir / "index.html").exists():
        return "HTML · CSS · JS"
    return "Multi-Stack"


def discover_local_projects(extra_roots: list[Path] | None = None) -> list[dict[str, Any]]:
    projects: list[dict[str, Any]] = []
    seen_paths: set[str] = set()

    def register(
        name: str,
        folder: Path,
        featured: bool = False,
        layer: str = "Projeto Local",
        layer_code: str = "local",
        role: str = "",
        pillar: bool = False,
    ) -> None:
        resolved = str(folder.resolve())
        if resolved in seen_paths or not folder.is_dir():
            return
        seen_paths.add(resolved)
        projects.append(
            {
                "id": f"local-{len(projects) + 1}",
                "name": name,
                "path": resolved,
                "stack": _detect_stack(folder),
                "has_spec": (folder / "PROJECT_SPEC.md").exists(),
                "has_plan": (folder / "MVP_PLAN.md").exists(),
                "has_git": (folder / ".git").exists(),
                "featured": featured,
                "pillar": pillar,
                "layer": layer,
                "layer_code": layer_code,
                "role": role,
                "source": "local",
            }
        )

    for pillar in ECOSYSTEM_PILLARS:
        register(
            pillar["name"],
            pillar["path"],
            featured=True,
            layer=pillar["layer"],
            layer_code=pillar["layer_code"],
            role=pillar["role"],
            pillar=True,
        )

    roots = extra_roots if extra_roots is not None else DEFAULT_SCAN_ROOTS
    for root in roots:
        if not root.exists() or not root.is_dir():
            continue
        for child in sorted(root.iterdir(), key=lambda p: p.name.lower()):
            if not child.is_dir() or child.name.startswith("."):
                continue
            if child.name.lower() in {"multiverso io", "projetos"}:
                continue
            register(child.name, child, featured=(child.name.lower() in {"censoceeps", "classroomvote", "io_hub", "hemera-react-main"}))

    return projects


def load_catalog_92() -> list[dict[str, Any]]:
    path = DATA_DIR / "catalog_92.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def load_github_repos(refresh: bool = False, username: str = "ianofc") -> list[dict[str, Any]]:
    cache_path = DATA_DIR / "github_repos.json"
    if refresh:
        try:
            req = urllib.request.Request(
                f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated",
                headers={"Accept": "application/vnd.github.v3+json", "User-Agent": "IO-Hub"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            compact = [
                {
                    "name": r["name"],
                    "full_name": r["full_name"],
                    "html_url": r["html_url"],
                    "ssh_url": r["ssh_url"],
                    "language": r.get("language") or "Multi",
                    "description": r.get("description") or f"Repositório GitHub {r['full_name']}",
                    "updated_at": r.get("updated_at", ""),
                    "stargazers_count": r.get("stargazers_count", 0),
                }
                for r in raw
            ]
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(json.dumps(compact, indent=2, ensure_ascii=False), encoding="utf-8")
            return compact
        except Exception:
            pass

    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))
    return []


def create_hub_app() -> FastAPI:
    app = FastAPI(
        title="IO Hub — Central de Projetos Penta-Spec",
        version="2.0.0",
        description="Launcher estilo Netflix (Aurora Glass Light Mode) com ferramentas Penta-Spec de 1 clique.",
    )

    for static_name in ("css", "js", "data", "assets"):
        static_dir = HUB_DIR / static_name
        if static_dir.is_dir():
            app.mount(f"/{static_name}", StaticFiles(directory=str(static_dir)), name=static_name)

    @app.get("/")
    def serve_index() -> FileResponse:
        return FileResponse(str(HUB_DIR / "index.html"))

    @app.get("/api/hub/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "service": "io-hub",
            "gemini_key_configured": bool(os.getenv("GEMINI_API_KEY")),
            "catalog_count": len(load_catalog_92()),
        }

    @app.get("/api/hub/projects")
    def get_projects(refresh_github: bool = Query(default=False)) -> dict[str, Any]:
        return {
            "gemini_key_configured": bool(os.getenv("GEMINI_API_KEY")),
            "local_projects": discover_local_projects(),
            "github_repos": load_github_repos(refresh=refresh_github),
            "catalog_92": load_catalog_92(),
        }

    @app.get("/api/hub/inspect")
    def inspect_project(target: str = Query(...)) -> dict[str, Any]:
        root = Path(target).resolve()
        if not root.exists() or not root.is_dir():
            raise HTTPException(status_code=404, detail=f"Pasta não encontrada: {root}")

        spec_path = root / "PROJECT_SPEC.md"
        plan_path = root / "MVP_PLAN.md"
        spec_text = spec_path.read_text(encoding="utf-8", errors="ignore") if spec_path.exists() else ""
        plan_text = plan_path.read_text(encoding="utf-8", errors="ignore") if plan_path.exists() else ""
        backups_dir = root / ".spec_backups"
        backups = sorted(p.name for p in backups_dir.iterdir() if p.is_dir()) if backups_dir.exists() else []

        return {
            "project": str(root),
            "stack": _detect_stack(root),
            "has_spec": spec_path.exists(),
            "has_plan": plan_path.exists(),
            "tasks": core.list_plan_task_numbers(plan_text) if plan_text else [],
            "backups": backups,
            "spec_content": spec_text,
            "plan_content": plan_text,
        }

    @app.post("/api/hub/scan")
    def run_scan(req: ScanPayload) -> dict[str, Any]:
        try:
            if req.target.startswith(("http://", "https://")):
                data = core.scan_github_repo(req.target, token=req.gh_token)
                out_dir = DATA_DIR / "remote_specs"
                out_dir.mkdir(parents=True, exist_ok=True)
                output_path = out_dir / f"{data['project_name']}_SPEC.md"
            else:
                data = core.scan_local_project(req.target)
                output_path = Path(req.target).resolve() / "PROJECT_SPEC.md"

            spec_md = core.generate_spec_markdown(data, model=req.model)
            output_path.write_text(spec_md, encoding="utf-8")
            return {
                "output_path": str(output_path),
                "project_name": data["project_name"],
                "spec_content": spec_md,
            }
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/hub/plan")
    def run_plan(req: PlanPayload) -> dict[str, Any]:
        try:
            root = Path(req.project).resolve()
            spec_path = root / "PROJECT_SPEC.md"
            if not spec_path.exists():
                raise FileNotFoundError(
                    f"PROJECT_SPEC.md não encontrado em {root}. Execute 'IRIS Scan' primeiro."
                )
            plan_md = core.generate_mvp_plan(
                spec_path.read_text(encoding="utf-8"), req.goal, model=req.model
            )
            plan_path = root / "MVP_PLAN.md"
            plan_path.write_text(plan_md, encoding="utf-8")
            return {
                "output_path": str(plan_path),
                "tasks": core.list_plan_task_numbers(plan_md),
                "plan_content": plan_md,
            }
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/hub/run")
    def run_loop(req: RunPayload) -> dict[str, Any]:
        try:
            return core.run_closed_loop_task(
                project_root=Path(req.project).resolve(),
                task_number=req.task,
                max_retries=req.max_retries,
                test_cmd=req.test_cmd,
                skip_semantic=req.static_only,
                no_rollback=req.no_rollback,
            )
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/hub/audit")
    def run_static_audit(req: AuditPayload) -> dict[str, Any]:
        try:
            root = Path(req.project).resolve()
            if not root.exists() or not root.is_dir():
                raise FileNotFoundError(f"Diretório não encontrado: {root}")

            files_to_check: list[str] = []
            if req.task is not None:
                mf = root / ".spec_backups" / f"task_{req.task}" / "manifest.json"
                if not mf.exists():
                    raise FileNotFoundError(f"Manifesto não encontrado em {mf}")
                manifest = json.loads(mf.read_text(encoding="utf-8"))
                files_to_check = manifest.get("updated_files", []) + manifest.get("created_files", [])
            else:
                for cur, dirs, files in os.walk(root):
                    dirs[:] = sorted(d for d in dirs if d not in core.IGNORE_DIRS and not d.startswith("."))
                    for fname in sorted(files):
                        fp = Path(cur) / fname
                        if fp.suffix in core.CODE_EXTENSIONS:
                            files_to_check.append(str(fp.relative_to(root)).replace("\\", "/"))
                            if len(files_to_check) >= req.max_files:
                                break
                    if len(files_to_check) >= req.max_files:
                        break

            violations = core.run_static_checks(root, files_to_check)
            has_critical = any(v.severity.upper() == "CRITICAL" for v in violations)
            return {
                "project": str(root),
                "files_checked": len(files_to_check),
                "passed": not has_critical,
                "violations_count": len(violations),
                "violations": [v.model_dump() for v in violations[:50]],
            }
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/hub/rollback")
    def run_rollback(req: RollbackPayload) -> dict[str, Any]:
        try:
            return core.restore_task_backup(Path(req.project).resolve(), req.task)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/hub/architecture")
    def get_architecture() -> dict[str, Any]:
        evo_registry = PENTAIA_DIR / "sandbox" / "runtime" / "evolutions" / "registry.json"
        evolutions: list[dict[str, Any]] = []
        if evo_registry.exists():
            try:
                evolutions = json.loads(evo_registry.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                evolutions = []
        return {
            "rule": "PentaIA cuida do software e experiencia do usuario (Runtime); AI Agent CLI (penta-spec-cli) cuida do codigo e auto-evolucao segura (Build-Time); Produtos entregam dominio; IO Hub governa tudo.",
            "pillars": [
                {
                    "key": p["key"],
                    "name": p["name"],
                    "layer": p["layer"],
                    "layer_code": p["layer_code"],
                    "role": p["role"],
                    "path": str(p["path"]),
                    "exists": p["path"].is_dir(),
                    "has_architecture_doc": (p["path"] / "ECOSYSTEM_ARCHITECTURE.md").exists(),
                }
                for p in ECOSYSTEM_PILLARS
            ],
            "pentaia_evolutions_count": len(evolutions),
            "pentaia_evolutions": evolutions[:20],
        }

    @app.post("/api/hub/doctor")
    def run_doctor(req: ProjectTargetPayload) -> dict[str, Any]:
        try:
            root = Path(req.project).resolve()
            if not root.exists() or not root.is_dir():
                raise FileNotFoundError(f"Diretório não encontrado: {root}")
            return core.run_project_doctor(root).model_dump()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/api/hub/qa")
    def run_qa(req: ProjectTargetPayload) -> dict[str, Any]:
        try:
            root = Path(req.project).resolve()
            if not root.exists() or not root.is_dir():
                raise FileNotFoundError(f"Diretório não encontrado: {root}")
            return core.analyze_qa_coverage(root).model_dump()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/hub/memory")
    def get_memory(project: str = Query(...)) -> dict[str, Any]:
        try:
            root = Path(project).resolve()
            if not root.exists() or not root.is_dir():
                raise FileNotFoundError(f"Diretório não encontrado: {root}")
            return core.load_project_memory(root)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    return app


app = create_hub_app()

if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("IO_HUB_PORT", "8888"))
    print(f"🚀 [IO Hub Netflix Edition] Rodando em http://127.0.0.1:{port}")
    uvicorn.run(app, host="127.0.0.1", port=port)
