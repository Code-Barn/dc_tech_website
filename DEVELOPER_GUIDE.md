# Developer Guide — DC_Tech Platform Website

## 1. Project Profile & Strategic Posture

**Mission:** High-performance, low-dependency interactive landing node rendering our defensive cyber-security posture profile and rapid triage client intake systems.

**Layout Strategy:** Division between `config/` (system mechanics settings and paths) and `apps/` (granular functionality blocks), matching our corporate architecture pattern.

```
dc_tech_website/
├── config/             # Django project configuration
│   ├── settings.py     # environ-driven, apps/ on sys.path
│   ├── urls.py         # root URL routing
│   ├── wsgi.py         # WSGI application
│   └── asgi.py         # ASGI application
├── apps/               # Internal application modules
│   └── core/           # Landing page & intake system
├── manage.py
├── Dockerfile
├── docker-entrypoint.sh
└── pyproject.toml
```

---

## 2. Technology Execution Matrix

| Layer | Technology |
|---|---|
| Engine Language | Python 3.13+ |
| Framework Baseline | Django 6.0.x |
| Package Control | uv workspace tracker (`pyproject.toml` / `uv.lock`) |
| Delivery Server | Gunicorn + WhiteNoise asset compression pipeline |
| Container Runtime | Multi-stage Docker build (python:3.13-slim) |

### Design Theme Baseline: "Defensive Cyber-Grit"

Custom utility-driven palette defined via Tailwind CSS configuration:

- **Primary Onyx Baseline:** `#0B0F19`
- **Cards / Surfaces:** Slate-gray variants (`#131826`, borders `#1E2538`)
- **Foreground Typography:** Stark White (`#FFFFFF`) paired with clean sans-serif prose (Inter, system-ui)
- **Monospace / HUD Elements:** JetBrains Mono, Fira Code, ui-monospace
- **Accent Green (Operational):** `#10B981`
- **Accent Amber (Warning):** `#F59E0B`

All icons are inline SVGs. Zero external font or image dependencies.

---

## 3. Persistent Data Model Blueprint

### `IntakeRequest`
Structured records capturing telemetry and connection strings cleanly.

| Field | Type | Notes |
|---|---|---|
| `identity` | CharField(255) | Contact name |
| `email` | EmailField | Contact email |
| `telemetry` | TextField | Incident description / system telemetry |
| `node_path` | CharField(100) | Context path (default `"root"`, db_index) |
| `created_at` | DateTimeField | auto_now_add |

### `CapabilityCard`
Component configurations driving service grids.

| Field | Type | Notes |
|---|---|---|
| `title` | CharField(255) | Card heading |
| `focus` | TextField | Descriptive body text |
| `tech_tag` | CharField(255) | e.g. `[ CAPABILITY_01: EMERGENCY_RESPONSE ]` |
| `node_path` | CharField(255) | Default `"root"`, db_index |
| `order` | PositiveIntegerField | Sort order (default 0) |

**Meta:** `ordering = ["order"]`

### `VerifiedImpact`
Structured data feed validating horizontal infinite log testimonial animations.

| Field | Type | Notes |
|---|---|---|
| `status_tag` | CharField(255) | e.g. `STATUS: MITIGATED` |
| `quote` | TextField | Testimonial body |
| `client_info` | CharField(255) | e.g. `Operations Director, Manufacturing Firm` |
| `node_path` | CharField(255) | Default `"root"`, db_index |
| `is_active` | BooleanField | Default True |

### `RemediationLog`
Executive response log outputs.

| Field | Type | Notes |
|---|---|---|
| `vector` | CharField(255) | Attack vector name |
| `remediation` | TextField | Remediation description |
| `node_path` | CharField(255) | Default `"root"`, db_index |
| `created_at` | DateTimeField | auto_now_add |
| `is_active` | BooleanField | Default True |

**Meta:** `get_latest_by = "created_at"`

---

## 4. Multi-Node Path & Routing Logic

### Core Mechanism

Content blocks map directly to an indexed `node_path` string field (defaulting to `"root"`). The `landing_page` view in `apps/core/views.py` filters all querysets by `node_path="root"`:

```python
capabilities = CapabilityCard.objects.filter(node_path="root").order_by("order")
testimonials = VerifiedImpact.objects.filter(node_path="root", is_active=True)
remediation_log = RemediationLog.objects.filter(node_path="root", is_active=True).latest("created_at")
```

### Legal Vertical: `/solutions/legal/`

The legal practice vertical demonstrates the node_path routing pattern in production:

| Aspect | Implementation |
|---|---|
| URL route | `path("solutions/legal/", views.landing_page, {"node_path": "legal"}, name="legal_solutions")` |
| View behavior | Accepts `node_path="root"` default; filters all querysets by the active path |
| Hero content | Switched via `HERO_MAP` dict — legal headline, terminal audit strings, ABA Rule 1.6(C) compliance banner |
| Capability cards | 3 legal-specific cards (`INTAKE_ISOLATION`, `PERIMETER_ARMOR`, `COLD_DATA_VAULT`) |
| Remediation log | Compromised Office Directory Structure entry |
| Intake tracking | Submissions record `node_path="legal"` for downstream routing |

The unified `landing.html` template renders all sections from context variables (`hero_headline`, `hero_sub_text`, `terminal_lines`, `capabilities`, `testimonials`, `remediation_log`), making path swapping a pure data concern.

### Expansion Horizon

New targeted locations or alternative technical offerings (e.g., `/solutions/dekalb/`, `/solutions/rockford/`) drop cleanly into place behind new path-scoped view constraints without demanding duplicate pod clusters, specialized subdomains, or complex CORS handshakes.

**Pattern:**
1. Set `node_path` on relevant rows to a scoped identifier (e.g., `"dekalb"`, `"rockford"`)
2. Add a new URL pattern in `apps/core/urls.py` pointing to `views.landing_page` with the `node_path` kwarg
3. Reuse the same template and models — zero duplication

This eliminates the need for separate site instances or complex routing middleware when expanding coverage to new regions or service lines.

### External Verification Nodes

Three terminal-style anchor blocks sit at the base of the `<main>` canvas for customer reputation signals without visual noise:

| Node | Label | Purpose |
|---|---|---|
| `PUBLIC_NODE_01` | `GOOGLE_VERIFIED_POSTURE` | Google Business Profile feedback submission path |
| `PUBLIC_NODE_02` | `META_FEDERATED_LOG` | Facebook / Meta communications monitoring |
| `PUBLIC_NODE_03` | `GIT_SOURCE_REPOSITORY` | Source code and application blueprint access |

- Laid out as a `grid-cols-1 sm:grid-cols-3` row with `border-gray-800` card borders
- Borders transition to `accent-green/50` on hover/focus (`transition-colors duration-200`)
- Anchors use `href="#"` placeholders ready for environment variable injection
- Typography is strictly `font-mono text-xs` with stark white labels and muted prose

---

## 5. Inbound Telemetry Notification Pipelines

When a client submits the intake form, the `landing_page` view in `apps/core/views.py` executes a two-phase pipeline:

1. **Persistence** — The payload (identity, email, telemetry, `node_path`) is committed to the PostgreSQL `IntakeRequest` table.
2. **Notification** — Immediately after the database write, the view formats a structured operational diagnostic message and dispatches it to `dc_tech@iyou.me` via Django's email framework.

### Email Wire Format

The message body is rendered as a monospace terminal block suitable for log aggregation:

```
================═══════════════════════════════════════
[SYSTEM TELEMETRY ALERT]: INBOUND LOG CAPTURED
================═══════════════════════════════════════
TIMESTAMP: 2026-06-19 20:38:48 UTC
INGRESS ROUTE LAYER: /solutions/legal/

IDENTITY / COMPANY:
> ACME Corp

SECURE COMMUNICATION NODE:
> legal@acme.com

INCIDENT DESCRIPTION / HARDENING DIAGNOSTICS:
-------------------------------------------------------
[Full telemetry text]
-------------------------------------------------------
STATUS: COPIED TO COLD PERSISTENCE DATABASE
================═══════════════════════════════════════
```

The subject line encodes the originating node path for quick triage: `[DC_TECH ALERT] New Intake Connection Request - Node: {node_path}`.

### Failure Isolation

The `send_mail` call is wrapped in a `try/except` block that logs exceptions via `logging.getLogger(__name__)`. If the upstream SMTP relay is unreachable, the view still returns `{"ok": true}` to the client — a mail delivery failure never surfaces as a 500 error.

### Credential Isolation

Email credentials (`EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`) are never baked into the codebase or container image. They are injected at runtime via:

- **Local development:** `django-environ` reads from `.env` (git-ignored)
- **Production:** Kubernetes `ExternalSecret` → `dc-tech-secret` → pod environment variables

The `EMAIL_BACKEND` defaults to `django.core.mail.backends.console.EmailBackend` when no SMTP variables are provided, so local testing functions without any external relay dependency.

---

## 6. Deployment Pipeline

### Docker Build

```bash
docker build -t dc-tech-web:latest .
```

Multi-stage build:
- **Stage 1 (builder):** Compiles Python dependencies with `uv sync --frozen --no-dev --no-editable`
- **Stage 2 (runtime):** Copies compiled `.venv` and application code, runs `collectstatic`, drops privileges to `appuser` (UID/GID 10001)

### Entrypoint Behavior (`docker-entrypoint.sh`)

1. Run database migrations (`migrate --noinput`)
2. Seed static content nodes (`seed_content`)
3. Launch Gunicorn on `0.0.0.0:8000` (4 workers, 60s timeout)

### Environment Variables

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `SECRET_KEY` | Yes | — | Django secret key |
| `DEBUG` | No | `False` | Debug mode |
| `DATABASE_URL` | No | `sqlite:///db.sqlite3` | Database connection string |

---

## 7. Content Management

Run the idempotent seeder to populate the database with initial content:

```bash
uv run python manage.py seed_content
```

The seeder checks for existing records before inserting — safe to run repeatedly.
