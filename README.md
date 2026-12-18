<!-- cdaprod:branding:start -->
<p align="center">
  <img src="https://raw.githubusercontent.com/Cdaprod/Cdaprod/main/assets/branding/logo.svg#gh-light-mode-only" alt="Cdaprod/" width="80%">
  <img src="https://raw.githubusercontent.com/Cdaprod/Cdaprod/main/assets/branding/logo-dark.svg#gh-dark-mode-only" alt="Cdaprod/" width="80%">
</p>
<!-- cdaprod:branding:end -->

# cad-agent-local

A local-first, zero-API-cost agentic coding + CAD workstation built around:

- **Goose** — autonomous coding/automation agent, containerized.
- **Ollama** — local open-weight inference (native on macOS by default for Metal acceleration).
- **FreeCAD MCP Bridge** — control a live native FreeCAD session over MCP.
- **Blender Open MCP** — control a live native Blender session over MCP.
- **Docker Compose** — isolates the agent from the host while mounting only the project you select.

No OpenAI key. No Anthropic key. No paid token API is required.

> The software is free/open source, but local inference consumes your own CPU/GPU/RAM and power. Initial setup also downloads container images, MCP projects, and an Ollama model.

## Architecture

```text
                         macOS HOST

  ┌──────────────────────────────────────────────────────────────┐
  │ Ollama :11434                 FreeCAD.app                   │
  │ local model                   MCP Bridge :39280 (loopback)  │
  │      ▲                               │                      │
  │      │                               ▼                      │
  │      │                         relay :39281                 │
  │      │                               ▲                      │
  │      │                               │                      │
  │      │     Blender.app :9876 ◀ Blender Open MCP :8000      │
  └──────┼───────────────────────────────┼──────────────────────┘
         │                               │
         │ host.docker.internal          │
         ▼                               ▼
  ┌──────────────────────────────────────────────────────────────┐
  │ Docker: ghcr.io/aaif-goose/goose                           │
  │                                                              │
  │ /workspace  ← ONLY the project directory you choose          │
  │ developer tools + FreeCAD MCP + Blender MCP                  │
  └──────────────────────────────────────────────────────────────┘
```

Why native Ollama on a Mac? Docker Desktop does not give a Linux container direct Apple Metal GPU acceleration. Running Ollama natively lets it use Apple Silicon efficiently while the **agent itself remains containerized**.

## Recommended model

Default:

```bash
qwen3-coder:30b
```

It is an Ollama-published 30B MoE coding model with tool support and a 256K native context window. It is roughly a 19 GB download. A newer alternative is:

```bash
qwen3.6:35b-a3b
```

which is roughly 23 GB and is aimed heavily at agentic coding. Change `GOOSE_MODEL` in `.env` at any time.

If the machine is memory-constrained, choose a smaller tool-capable Ollama model. Do **not** use a model without tool/function calling; MCP autonomy depends on tool calls.

---

# 1. Extract and initialize

```bash
unzip cad-agent-local.zip
cd cad-agent-local
./bin/bootstrap
```

`bootstrap` will:

1. Create `.env` from `.env.example`.
2. Create the Goose runtime configuration.
3. Clone the Blender Open MCP project under ignored `vendor/`.
4. Clone the FreeCAD MCP Bridge under ignored `vendor/`.
5. Create a local Python virtual environment.
6. Install Blender Open MCP into that venv.
7. Copy FreeCAD MCP Bridge into the normal FreeCAD Mod location on macOS/Linux.
8. Stage the Blender add-on for installation.

The cloned third-party projects are deliberately **not committed into this repo**. Their own licenses remain authoritative.

---

# 2. Start Ollama and pull the model

Install Ollama natively first if necessary.

macOS with Homebrew:

```bash
brew install --cask ollama
```

Launch Ollama.app, or start the daemon according to your Ollama installation.

Then:

```bash
./bin/model-pull
```

The default model is controlled by `.env`:

```dotenv
GOOSE_MODEL=qwen3-coder:30b
```

Check it:

```bash
curl http://127.0.0.1:11434/api/tags
```

### Optional Docker Ollama

For Linux/CPU-only testing you can instead run:

```bash
docker compose --profile docker-ollama up -d ollama
```

On Apple Silicon this is **not** the recommended inference path because native Ollama can use Metal while Docker Desktop's Linux VM does not expose Metal directly.

---

# 3. FreeCAD MCP

The package installs `CREATeNG/freecad-mcp-bridge` into the FreeCAD Mod directory when possible.

Restart FreeCAD after bootstrap.

Then:

1. Look for **MCP Bridge** in FreeCAD.
2. Click its toolbar toggle.
3. Confirm FreeCAD reports:

```text
MCP Bridge: Listening on 127.0.0.1:39280
```

The upstream bridge intentionally binds **loopback only**. That is a good security default. Because our Goose agent is inside Docker Desktop, `./bin/cad-bridges` adds a small TCP relay from host port `39281` to FreeCAD's loopback `39280`.

The relay contains no AI code and does not interpret traffic; it is simply bidirectional TCP forwarding.

### Security note

FreeCAD MCP can execute Python inside your live FreeCAD process. Treat it like macro-level access. Only run the bridge while you intend the local agent to control FreeCAD.

Stop our host relay with:

```bash
./bin/bridges-stop
```

And toggle MCP Bridge off in FreeCAD when finished.

---

# 4. Blender MCP

Bootstrap stages the add-on here:

```text
runtime/blender-addon/blender_open_mcp_addon.py
```

In Blender:

```text
Edit
  → Preferences
  → Add-ons
  → Install from Disk...
  → runtime/blender-addon/blender_open_mcp_addon.py
```

Enable the add-on.

Then in the 3D Viewport:

```text
N
  → Blender MCP
  → Start MCP Server
```

The Blender add-on normally listens on TCP `127.0.0.1:9876`.

Our host-side Blender MCP process connects to that port and exposes streamable HTTP MCP at:

```text
http://127.0.0.1:8000/mcp
```

Start both CAD-facing host bridges with:

```bash
./bin/cad-bridges
```

Logs are written to:

```text
runtime/logs/
```

---

# 5. Validate everything

```bash
./bin/doctor
```

You want roughly:

```text
== executables ==
✓ docker --version
✓ git --version
✓ python3 --version
✓ ollama --version

== services ==
✓ Ollama :11434
✓ Blender MCP :8000
✓ FreeCAD MCP Bridge :39280
✓ FreeCAD Docker relay :39281
```

If FreeCAD fails, make sure its MCP toolbar toggle is on.

If Blender fails, make sure its Blender MCP N-panel server is running before starting `./bin/cad-bridges`.

---

# 6. Point the agent at a project

Nothing under your home directory is automatically mounted into Goose.

You explicitly select a project:

```bash
PROJECT_DIR="$HOME/Projects/cad-toolbox" ./bin/agent
```

or:

```bash
PROJECT_DIR="$HOME/Projects/pi5-st7735-evf" ./bin/agent
```

Inside the agent container that directory becomes:

```text
/workspace
```

This is intentional isolation. If Goose cannot see some random host file, that is expected.

---

# 7. Run a one-shot autonomous job

```bash
PROJECT_DIR="$HOME/Projects/cad-toolbox" \
  ./bin/agent \
  "Inspect this repo, run its tests, identify the highest-priority failing issue, implement a fix, validate it, and leave a WORKLOG.md. Do not push anything."
```

Goose exits when it believes the task is complete or when it reaches `GOOSE_MAX_TURNS`.

Default:

```dotenv
GOOSE_MAX_TURNS=250
```

For early testing I recommend reducing that to `25` or `50`.

---

# 8. CAD smoke tests

## FreeCAD

Open FreeCAD and toggle MCP Bridge on, then:

```bash
PROJECT_DIR="$PWD" ./bin/agent-run "$PWD" prompts/freecad-smoke-test.md
```

That prompt is intentionally conservative: it inspects your live documents but creates a **new** document for its test solid rather than mutating your work.

## Blender

With the Blender MCP server active:

```bash
PROJECT_DIR="$PWD" ./bin/agent-run "$PWD" prompts/blender-smoke-test.md
```

It creates a separate `MCP_Smoke_Test` collection and does not delete existing objects.

---

# 9. Give it an actual CAD task

Example:

```bash
PROJECT_DIR="$HOME/Projects/cad-toolbox" ./bin/agent "$(cat <<'PROMPT'
First read /opt/cad-agent/prompts/cad-worker.md and obey it.

There is an enclosure project in this repository.

Use FreeCAD MCP to inspect the open enclosure model and identify the Pi 5 and X1301 reference components. Treat those reference objects as immutable.

Create a new revision. Build rear-panel cutters for Ethernet, USB-A, and USB-C with practical printing clearance. Apply the cuts only to the enclosure rear body. Recompute after each major operation and inspect for invalid solids.

Use repository scripts when a deterministic scripted operation is cleaner than interactive CAD.

Do not overwrite the original FCStd file. Export the validated revision as STEP and STL under exports/. Record every changed file and validation result in WORKLOG.md. Do not push to git.
PROMPT
)"
```

---

# 10. How the agent decides which tool to use

A useful division of responsibility is:

```text
FreeCAD MCP
  BREP
  STEP
  Sketcher
  Part / PartDesign
  pads / pockets
  parametric mechanical geometry
  dimensional inspection

Blender MCP
  mesh editing
  modifiers
  visualization
  viewport/render feedback
  mesh-region transformations

Shell / repository Python
  build123d
  trimesh
  scipy
  manifold3d
  unit tests
  deterministic pipelines
```

For a Voronoi grip workflow, for example:

```text
FreeCAD STEP reference
        ↓
mesh export
        ↓
repo SciPy/trimesh Voronoi code
        ↓
Blender visual inspection / modifiers
        ↓
manifold validation
        ↓
STL / GLB
```

---

# 11. Native Goose fallback

For MCP troubleshooting, it is sometimes useful to remove Docker networking from the equation.

Install Goose natively:

```bash
curl -fsSL https://github.com/aaif-goose/goose/releases/download/stable/download_cli.sh | bash
```

Then:

```bash
./bin/native-agent
```

Native mode talks directly to:

```text
FreeCAD: http://127.0.0.1:39280/mcp
Blender: http://127.0.0.1:8000/mcp
Ollama:  http://127.0.0.1:11434
```

If native mode works and Docker mode does not, the issue is almost certainly host/container networking rather than MCP or the model.

---

# 12. Repository layout

```text
cad-agent-local/
├── .env.example
├── .gitignore
├── compose.yml
├── Makefile
├── README.md
├── LICENSE
│
├── bin/
│   ├── bootstrap
│   ├── model-pull
│   ├── install-freecad-addon
│   ├── install-blender-addon
│   ├── cad-bridges
│   ├── bridges-stop
│   ├── doctor
│   ├── agent
│   ├── agent-run
│   └── native-agent
│
├── config/
│   └── goose-config.yaml
│
├── prompts/
│   ├── cad-worker.md
│   ├── freecad-smoke-test.md
│   └── blender-smoke-test.md
│
├── scripts/
│   ├── tcp_relay.py
│   └── render_goose_config.py
│
├── examples/
│   └── run-freecad-smoke.sh
│
└── tests/
    └── test_relay.py
```

Generated/installed content is ignored:

```text
.env
.venv/
vendor/
runtime/
exports/
```

---

# 13. Useful commands

```bash
make bootstrap
make model
make bridges
make doctor
make agent
make stop
```

Show logs:

```bash
tail -f runtime/logs/blender-mcp.log
tail -f runtime/logs/freecad-relay.log
```

See the Goose container command without preserving a container:

```bash
docker compose run --rm goose --help
```

List local Ollama models:

```bash
ollama list
```

Change model:

```bash
sed -i.bak 's/^GOOSE_MODEL=.*/GOOSE_MODEL=qwen3.6:35b-a3b/' .env
./bin/model-pull
```

---

# 14. Unattended operation guardrails

This project deliberately defaults to a bounded agent loop rather than infinite autonomy.

Before leaving it running on an important repo:

```bash
git status
git branch --show-current
git tag pre-local-agent-$(date +%Y%m%d-%H%M%S)
```

Prefer a work branch:

```bash
git switch -c agent/cad-task
```

The supplied `cad-worker.md` tells the agent to:

- inspect before editing,
- preserve imported references,
- avoid overwriting sole CAD originals,
- recompute and validate geometry,
- run tests,
- inspect diffs,
- write a work log,
- avoid pushing/publishing unless explicitly requested.

Those are instructions, **not a security boundary**. The real security boundary is the Docker mount: only mount repos you are willing to let the agent modify.

---

# 15. Troubleshooting

## Goose acts like a chatbot and will not call tools

Usually the local model is the problem, not MCP. Use a model with explicit tool support and enough context. Try `qwen3-coder:30b` or a sufficiently capable Qwen 3.6 variant.

## Ollama works on host but Goose says connection refused

Inside Docker the host is:

```text
host.docker.internal
```

The default `.env` already sets:

```dotenv
OLLAMA_HOST=http://host.docker.internal:11434
```

## FreeCAD is visible natively but not from Docker

Check:

```bash
lsof -nP -iTCP:39280 -sTCP:LISTEN
lsof -nP -iTCP:39281 -sTCP:LISTEN
```

Then restart:

```bash
./bin/bridges-stop
./bin/cad-bridges
```

## Blender MCP says it cannot reach Blender

The HTTP MCP server on `:8000` is separate from Blender's add-on socket on `:9876`.

Verify Blender itself has its MCP server started in the N-panel first.

## FreeCAD install path differs

FreeCAD can use versioned user-data directories. In the FreeCAD Python console run:

```python
FreeCAD.getUserAppDataDir()
```

Then put the cloned `freecad-mcp-bridge` repo under that directory's `Mod/` folder, or install MCP Bridge through FreeCAD's Addon Manager.

---

# Upstream projects

This orchestration repo does not vendor these projects; bootstrap clones/installs them from their upstream repositories:

- Goose: `aaif-goose/goose`
- Blender Open MCP: `dhakalnirajan/blender-open-mcp`
- FreeCAD MCP Bridge: `CREATeNG/freecad-mcp-bridge`
- Ollama

See each upstream project for its license, release notes, and security guidance.
