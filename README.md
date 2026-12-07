# IO Hub — Central de Projetos Estilo Netflix (Penta-Spec Launcher)

Central unificada da **IO Santos Consultoria** em **Tema Claro Aurora Glass** que lista:
1. **Projetos Locais** (`Desktop\VSCODE`, `MultiVerso IO`, `Hemera OS`)
2. **Repositórios GitHub (`ianofc`)** (52 repositórios escaneáveis via API)
3. **Catálogo Completo dos 92 Projetos** divididos em **4 níveis de complexidade** (`data/catalog_92.json`)

Ao clicar em qualquer projeto, você dispara com **1 clique**:
- **IRIS Scan** (`PROJECT_SPEC.md`)
- **ZIOS Plan** (`MVP_PLAN.md` atômico)
- **Construtor Auto-Fix** (`build -> audit -> fix`)
- **Heimdall Audit Estático** (instantâneo e offline)
- **Rollback Cirúrgico**

## Como rodar localmente (modo 1-clique completo)

```powershell
cd "C:\Users\Ian Santos\Desktop\VSCODE\io_hub"
python server.py
# Acesse: http://127.0.0.1:8888
```

## Testes

```powershell
pytest -v
```
