# 3DNetbox — STRIDE Threat Model & OWASP ASVS Control Mapping

**Version:** `1.0.0` (Phase 4 Gate Deliverable — Required Before Coding)
**Date:** `2026-12-22`
**Scope:** `netbox_3dnetbox` Django plugin, REST/GraphQL APIs, TypeScript/Three.js frontend, Local Asset Importer, Optional Monitoring Connector, and Offline Catalog/CI Pipeline.

---

## 1. Trust Boundaries & Assets

```mermaid
flowchart TB
    U["Authenticated NetBox User (Browser / WebGL)"] -- "TB1: HTTPS + Session/Token + CSRF" --> NB["NetBox 4.7 + netbox_3dnetbox Plugin"]
    NB -- "TB2: ORM (.restrict(user, action))" --> DB["PostgreSQL 15+ & Redis 6+"]
    NB -- "TB3: Validated Storage Write" --> MEDIA["Local Media Storage (Operator Uploads)"]
    NB -- "TB4: Allow-listed Server-Side HTTPS (Optional, Off by Default)" --> MON["Zabbix / Prometheus"]
    OFF["Offline Catalog Tools (CI / Dev only)"] -. "Never runs inside NetBox" .-> NB
```

### Assets to Protect
1. **Confidentiality of restricted NetBox inventory:** Hidden sites, racks, devices, cables, circuits, IPs, custom fields, and counts must **never** leak to unauthorized users.
2. **Integrity of NetBox database & room layouts:** Unauthorized edits, CSRF state changes, or concurrent overwrites.
3. **Browser execution integrity:** Protection against stored/reflected XSS via NetBox-supplied strings or malicious uploaded SVG/GLB assets.
4. **Server & internal network integrity:** Protection against SSRF, path traversal, decompression bombs, and supply-chain compromise.
5. **Secrets & credentials:** Monitoring API tokens, Django `SECRET_KEY`, and DB credentials.

---

## 2. STRIDE Threat Analysis

| Threat Category | Specific Threat Scenario | Severity | Mandatory Mitigation & Enforcement | Verification Test |
|---|---|---|---|---|
| **S — Spoofing** | Attacker crafts API request or WebSocket/fetch call impersonating another user or bypassing session auth. | High | Rely exclusively on NetBox's authentication middleware (`SessionAuthentication`, `TokenAuthentication`, `LoginRequiredMiddleware` / `LOGIN_REQUIRED`). Never implement custom token parsing or shared proxy tokens (`ADR-002`). | Integration test: anonymous requests return `401`/`403` on all plugin views & APIs. |
| **T — Tampering** | (1) Malicious user uploads a polyglot PNG, XSS-laden SVG, or glTF with external `uri` / oversized mesh.<br>(2) Attacker performs CSRF on rack placement or asset upload.<br>(3) Concurrent edit overwrites another operator's room layout. | High | (1) Strict magic-byte + parser validation (`Pillow` re-encode stripping EXIF/ICC + `MAX_IMAGE_PIXELS`; GLB binary parser rejecting any non-empty `buffers[].uri` or `images[].uri`, enforcing `<=10 MiB` and `<=100k` tris; **raw SVG uploads rejected by default**).<br>(2) Django `CsrfViewMiddleware` enforced on all state-changing endpoints; frontend reads CSRF token from DOM hidden input (`CSRF_COOKIE_HTTPONLY = True`).<br>(3) `ETag` / `If-Match` optimistic locking on `RoomLayout`/`RackPlacement` updates. | Unit + integration upload fuzz tests (polyglot, external URI GLB, SVG `<script>`, path traversal `../`, decompression bomb); CSRF rejection test. |
| **R — Repudiation** | Operator moves racks, overrides model mappings, uploads local assets, or exports snapshots without an audit trail. | Medium | All 6 plugin models inherit `PrimaryModel` (`ChangeLoggingMixin`), automatically recording `ObjectChange` entries (user, timestamp, pre/post diff) in NetBox's changelog. Local asset uploads record `sha256` and `uploaded_by`. | Integration test verifying `ObjectChange` row creation on add/change/delete. |
| **I — Information Disclosure (CRITICAL)** | (1) Restricted user views a room 3D scene and sees silhouettes, device counts, power totals, or rack utilization of hidden devices/racks.<br>(2) Cable trace traverses a hidden patch panel or remote device and leaks its name, rack, or site.<br>(3) Shared Redis/memory scene cache serves User A's unrestricted room JSON to User B.<br>(4) Secrets or stack traces leak in API errors or logs. | **Critical** | (1) **Every** queryset, `Count`/`Sum` aggregate, heatmap calculation, and export MUST call `.restrict(request.user, 'view')` (and `RestrictedPrefetch` in GraphQL).<br>(2) **Cable trace redaction:** Each hop in a `CablePath` is checked against the user's `view` permission; unauthorized intermediate/remote objects are replaced with `{"redacted": true, "reason": "permission_denied"}` (zero name/ID/rack/site leakage).<br>(3) **Zero cross-user inventory caching:** Only immutable static catalog/asset metadata may be cached globally; inventory payloads are computed per-user or keyed by `(user_id, permission_version)`.<br>(4) Secrets live solely in `PLUGINS_CONFIG` / env vars, never serialized in API/templates/logs. | **Dedicated Permission-Matrix Test Suite:** Restricted user with access to Site A / Rack 1 only queries Room, Site, Rack, Cable Trace, GraphQL, Search, and Exports — asserts **zero** leakage of Site B / Rack 2 / hidden devices / hidden cable hops / hidden counts. |
| **D — Denial of Service** | (1) Attacker uploads a 100 MP decompression-bomb PNG or 10M-triangle GLB.<br>(2) Unbounded room query tries to serialize 1,000 racks / 100,000 cables in one synchronous request.<br>(3) Complex GraphQL/filter query exhausts DB connections. | High | (1) Enforce strict upload caps (`5 MiB` / `4096×4096` raster before decode; `10 MiB` / `100k` tris GLB; `DATA_UPLOAD_MAX_MEMORY_SIZE`).<br>(2) Mandatory pagination (`limit` capped at `100` racks/page, `?start=` cursor pagination), `select_related`/`prefetch_related` query budgets, and `django-rq` background jobs for heavy imports.<br>(3) Respect NetBox's `MAX_PAGE_SIZE` and GraphQL depth/complexity limits. | Negative unit tests for oversized/bomb uploads; query-count (`assertNumQueries`) and pagination cap tests. |
| **E — Elevation of Privilege** | (1) Stored XSS via malicious NetBox device name, description, or custom field (`<img src=x onerror=...>`) executes JS in an admin's browser.<br>(2) SSRF via monitoring connector or user-supplied URL probes internal cloud metadata (`169.254.169.254`) or LAN services.<br>(3) Path traversal writes uploaded file outside `MEDIA_ROOT`. | **Critical** | (1) **XSS:** Frontend renders ALL NetBox strings via DOM `textContent` / canvas `fillText` — **zero** `innerHTML`, `dangerouslySetInnerHTML`, or `eval`. Strict CSP (`script-src 'self'; object-src 'none'`).<br>(2) **SSRF:** Plugin **never** fetches user-supplied URLs. Optional monitoring connector (Phase 5+, off by default) accepts **only** admin-configured `PLUGINS_CONFIG` base URLs on an explicit hostname allow-list with private-IP/link-local blocking (`169.254.0.0/16`, `127.0.0.0/8`, `::1`, `fc00::/7`) unless explicitly allow-listed by admin, TLS verification enabled, and short timeouts.<br>(3) **Path traversal:** Discard user filenames completely; store via Django `Storage.save()` using deterministic `<sha256[:2]>/<sha256>.<ext>`. | Playwright E2E XSS test injecting `<script>`/`<img onerror>` payloads into device/rack names and custom fields; SSRF unit test blocking metadata/loopback/non-allow-listed URLs; path traversal unit test. |

---

## 3. Supply-Chain & CI Security Controls

1. **Pinned Dependencies with Hashes:** Python lockfile (`requirements.lock` with `--generate-hashes`) and Node `package-lock.json` / `pnpm-lock.yaml` integrity hashes committed to repo.
2. **SBOM Generation:** CycloneDX SBOM generated in CI for both Python and frontend JS bundles.
3. **Dependency Audit:** `pip-audit` and `npm audit` run in CI (blocking on Critical/High vulnerabilities).
4. **SAST & Linting:** `ruff` (incl. Bandit `S` security rules), `mypy --strict`, `ESLint` strict TypeScript rules, and `bandit` / Semgrep in CI.
5. **Secret Scanning:** `gitleaks` / `detect-secrets` in CI ensuring zero tokens/keys are ever committed.
6. **Release License & Asset Gate:** `tools/assets/check_release_assets.py` and `tools/generate/glb_validator.py` run in CI; build fails immediately on any unpermitted license, SHA-256 mismatch, untracked file, or external glTF URI.

---

## 4. OWASP ASVS v4.0.3 (Level 2) Control Mapping

| ASVS Section | Control ID | Requirement Summary | 3DNetbox Implementation | Status / Target Phase |
|---|---|---|---|---|
| **V1 Architecture** | V1.1.2, V1.2.1 | Documented threat model and strict separation of trusted/untrusted components | `docs/THREAT_MODEL.md`; offline catalog crawler strictly separated from online NetBox plugin | **Done (Phase 4)** |
| **V2 Authentication** | V2.1–V2.10 | Rely on proven centralized authentication | Delegates 100% to NetBox 4.7 auth (`Session` + `Token`); no custom auth bypass | Phase 5 |
| **V4 Access Control** | V4.1.1, V4.1.2, V4.1.3, V4.2.1 | Enforce least privilege & object-level authorization on every request/endpoint | `.restrict(request.user, action)` on every view, REST ViewSet, GraphQL resolver, aggregate, trace, and export; `ObjectPermissionRequiredMixin`; permission-matrix CI suite | Phase 5 |
| **V5 Validation & Sanitization** | V5.1.3, V5.2.1, V5.3.3, V5.5.2 | Positive input validation, context-aware output encoding, XXE/SVG protection | DRF serializers + JSON Schema validation; `textContent`-only DOM rendering; raw SVG uploads rejected by default | Phase 5 |
| **V6 Cryptography / Secrets** | V6.2.1, V6.4.1 | Secrets stored only in config/env, never in code/logs/API | Monitoring credentials in `PLUGINS_CONFIG` / env only; redacted in serializer/logs; `gitleaks` in CI | Phase 5–6 |
| **V7 Error Handling & Logging** | V7.1.1, V7.4.1 | No sensitive data in logs/errors; audit trail of state changes | NetBox `ObjectChange` changelog via `PrimaryModel`; generic HTTP 400/403/404 responses without leaking existence of hidden objects | Phase 5 |
| **V8 Data Protection** | V8.2.1, V8.3.4 | Prevent cross-user cache leakage & sensitive data exposure | No cross-user inventory caching; strict `Cache-Control: private, no-store` on scene/trace APIs; immutable caching only for public bundled `CC0-1.0` GLBs | Phase 5 |
| **V12 File & Resources** | V12.1.1, V12.2.1, V12.3.1, V12.3.2, V12.5.1 | Upload size limits, magic-byte & content verification, path traversal prevention, `nosniff`, SSRF protection | `LOCAL_ASSET_IMPORTER.md` controls (`Pillow` re-encode, `glb_validator` external-URI block, SHA-256 storage path, `X-Content-Type-Options: nosniff`); zero user-supplied URL fetching | Phase 2 (Spec), Phase 3 (GLB Validator), Phase 5 (Plugin) |
| **V13 API & Web Services** | V13.1.1, V13.2.1, V13.4.1 | REST/GraphQL input validation, CSRF, HTTP method enforcement, GraphQL depth limits | DRF `NetBoxModelViewSet` + CSRF + `ETag`/`If-Match` + NetBox Strawberry GraphQL with `RestrictedPrefetch` | Phase 5 |
| **V14 Configuration & Supply Chain** | V14.2.1, V14.2.3, V14.4.3 | Pinned/audited dependencies, no untrusted CDNs, CSP headers | Local bundled JS/Three.js (zero CDN, zero `eval`), CSP-compatible, hashed lockfiles, SBOM, `pip-audit`/`npm audit`, `check_release_assets.py` | Phase 5–6 |
