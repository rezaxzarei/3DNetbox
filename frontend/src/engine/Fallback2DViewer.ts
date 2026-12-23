/**
 * 2D SVG Fallback Viewer mounted automatically when WebGL is unavailable or disabled.
 * Supports all 6 Scene v1 scopes with full keyboard accessibility (tabindex, role, Enter/Space/Escape)
 * and strictly safe createElementNS + textContent (zero innerHTML).
 */

import type {
  CableTracePayload,
  DeviceScenePayload,
  OverviewRoomRef,
  RackScenePayload,
  RoomScenePayload,
  ScenePayload,
  ThemeMode,
} from "../types/scene";
import { DetailsDrawer, createEl } from "../ui/DetailsDrawer";

const SVG_NS = "http://www.w3.org/2000/svg";

function svgEl<K extends keyof SVGElementTagNameMap>(
  tag: K,
  attrs: Record<string, string | number>,
  text?: string
): SVGElementTagNameMap[K] {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    el.setAttribute(k, String(v));
  }
  if (text !== undefined) el.textContent = text;
  return el;
}

function makeInteractive(el: SVGElement, label: string, onActivate: () => void): void {
  el.setAttribute("tabindex", "0");
  el.setAttribute("role", "button");
  el.setAttribute("aria-label", label);
  el.addEventListener("click", onActivate);
  el.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter" || ev.key === " ") {
      ev.preventDefault();
      onActivate();
    }
  });
}

export class Fallback2DViewer {
  private readonly drawer = new DetailsDrawer();
  private readonly onKeyDownBound: (ev: KeyboardEvent) => void;

  constructor(
    private readonly container: HTMLElement,
    private readonly scene: ScenePayload,
    private theme: ThemeMode
  ) {
    this.onKeyDownBound = (ev: KeyboardEvent) => {
      if (ev.key === "Escape") this.drawer.hide();
    };
    window.addEventListener("keydown", this.onKeyDownBound);
    this.render();
  }

  setTheme(mode: ThemeMode): void {
    this.theme = mode;
    this.render();
  }

  dispose(): void {
    window.removeEventListener("keydown", this.onKeyDownBound);
  }

  private render(): void {
    this.container.replaceChildren();
    this.container.setAttribute("data-render-mode", "2d-fallback");
    this.container.style.background = this.theme === "light" ? "#f8fafc" : "#0f172a";

    const banner = createEl(
      "div",
      "nb3d-fallback-banner",
      "2D Fallback Mode (WebGL unavailable) — Interactive SVG View"
    );
    Object.assign(banner.style, {
      padding: "8px 12px",
      background: this.theme === "light" ? "#e2e8f0" : "#1e293b",
      color: this.theme === "light" ? "#0f172a" : "#e2e8f0",
      fontSize: "12px",
      fontFamily: "system-ui, sans-serif",
    });
    this.container.append(banner, this.drawer.element);
    this.drawer.applyTheme(this.theme);

    if (this.scene.scope === "rack") {
      this.renderRack2D(this.scene);
    } else if (this.scene.scope === "room") {
      this.renderRoom2D(this.scene);
    } else if (this.scene.scope === "site") {
      this.renderOverview2D(this.scene.site.name, this.scene.site.visible_rack_count, this.scene.rooms);
    } else if (this.scene.scope === "location") {
      this.renderOverview2D(this.scene.location.name, this.scene.location.visible_rack_count, this.scene.rooms);
    } else if (this.scene.scope === "device") {
      this.renderDevice2D(this.scene);
    } else {
      this.renderCableTrace2D(this.scene);
    }
  }

  private renderRack2D(payload: RackScenePayload): void {
    const dims = payload.rack.dimensions_mm;
    const uHeight = dims.u_height;
    const startingUnit = dims.starting_unit ?? 1;
    const descUnits = Boolean(dims.desc_units);
    const uPx = 14;
    const colW = 300;
    const w = colW * 2 + 60;
    const h = uHeight * uPx + 56;
    const svg = svgEl("svg", {
      viewBox: `0 0 ${w} ${h}`,
      width: Math.min(w, 680),
      height: Math.min(h, 540),
      role: "img",
      "aria-label": `2D front and rear elevation of ${payload.rack.name}`,
    });
    svg.style.display = "block";
    svg.style.margin = "12px auto";

    const bgFill = this.theme === "light" ? "#e2e8f0" : "#111827";
    const labelColor = this.theme === "light" ? "#0f172a" : "#e2e8f0";
    const frontX = 20;
    const rearX = colW + 40;

    svg.append(
      svgEl("text", { x: frontX, y: 18, fill: labelColor, "font-size": 12, "font-family": "sans-serif" }, "Front Elevation"),
      svgEl("text", { x: rearX, y: 18, fill: labelColor, "font-size": 12, "font-family": "sans-serif" }, "Rear Elevation"),
      svgEl("rect", { x: frontX, y: 26, width: colW, height: uHeight * uPx, fill: bgFill, stroke: "#475569", "stroke-width": 2 }),
      svgEl("rect", { x: rearX, y: 26, width: colW, height: uHeight * uPx, fill: bgFill, stroke: "#475569", "stroke-width": 2 })
    );

    let zeroUIdx = 0;
    for (const dev of payload.devices) {
      if (dev.position_u === null) {
        const zx = rearX + colW - 18 - zeroUIdx * 16;
        zeroUIdx += 1;
        const g0 = svgEl("g", { style: "cursor:pointer" });
        g0.append(
          svgEl("rect", {
            x: zx,
            y: 34,
            width: 12,
            height: Math.max(uHeight * uPx - 16, 40),
            rx: 2,
            fill: dev.role_color || "#dc2626",
            stroke: "#e2e8f0",
            "stroke-width": 0.8,
          })
        );
        makeInteractive(g0, `0U Device ${dev.name}`, () => {
          this.drawer.show(
            dev.name,
            `Match: ${dev.match.match_method} (${dev.match.fidelity_tier})`,
            [
              { label: "Model", value: `${dev.manufacturer} ${dev.model}` },
              { label: "Position", value: "0U (Vertical)" },
              { label: "Role", value: dev.role || "Unassigned" },
            ],
            dev.url
          );
        });
        svg.append(g0);
        continue;
      }
      const slotFromBottom = descUnits
        ? uHeight - (dev.position_u - startingUnit) - dev.u_height
        : dev.position_u - startingUnit;
      const dh = Math.max(dev.u_height * uPx - 2, 10);
      const dy = 26 + (uHeight - slotFromBottom - dev.u_height) * uPx + 1;
      const bx = dev.face === "rear" ? rearX + 4 : frontX + 4;
      const g = svgEl("g", { style: "cursor:pointer" });
      g.append(
        svgEl("rect", {
          x: bx,
          y: dy,
          width: colW - 8,
          height: dh,
          rx: 2,
          fill: dev.role_color || "#3b82f6",
          stroke: "#e2e8f0",
          "stroke-width": 0.8,
        }),
        svgEl(
          "text",
          { x: bx + 8, y: dy + dh * 0.72, fill: "#ffffff", "font-size": 10, "font-family": "monospace" },
          `U${dev.position_u} ${dev.name}`
        )
      );
      makeInteractive(g, `Device ${dev.name} at U${dev.position_u} (${dev.face})`, () => {
        this.drawer.show(
          dev.name,
          `Match: ${dev.match.match_method} (${dev.match.fidelity_tier})`,
          [
            { label: "Model", value: `${dev.manufacturer} ${dev.model}` },
            { label: "Position", value: `U${dev.position_u} (${dev.u_height}U, ${dev.face})` },
            { label: "Role", value: dev.role || "Unassigned" },
          ],
          dev.url
        );
      });
      svg.append(g);
    }
    this.container.append(svg);
  }

  private renderRoom2D(payload: RoomScenePayload): void {
    const scale = 0.04;
    const w = Math.max(Math.round(payload.room.width_mm * scale), 600);
    const h = Math.max(Math.round(payload.room.depth_mm * scale), 400);
    const floorFill = this.theme === "light" ? "#f1f5f9" : "#0f172a";
    const svg = svgEl("svg", { viewBox: `0 0 ${w} ${h}`, width: "100%", height: "calc(100% - 36px)" });
    svg.append(svgEl("rect", { x: 0, y: 0, width: w, height: h, fill: floorFill, stroke: "#334155" }));

    for (const f of payload.facility_objects ?? []) {
      const rect = svgEl("rect", {
        x: f.x_mm * scale + 20,
        y: f.y_mm * scale + 20,
        width: Math.max(f.width_mm * scale, 12),
        height: Math.max(f.depth_mm * scale, 12),
        fill: "#0284c7",
        stroke: "#7dd3fc",
        style: "cursor:pointer",
      });
      makeInteractive(rect, `Facility ${f.name} (${f.kind})`, () => {
        this.drawer.show(f.name, `Facility (${f.kind})`, [
          { label: "Coordinates (mm)", value: `(${f.x_mm}, ${f.y_mm})` },
          { label: "Size (mm)", value: `${f.width_mm} x ${f.depth_mm}` },
        ]);
      });
      svg.append(rect);
    }

    for (const r of payload.racks) {
      const rx = r.x_mm * scale + 20;
      const ry = r.y_mm * scale + 20;
      const rw = (r.width_mm ?? 600) * scale;
      const rd = (r.depth_mm ?? 1070) * scale;
      const rect = svgEl("rect", {
        x: rx,
        y: ry,
        width: rw,
        height: rd,
        fill: "#1e40af",
        stroke: "#93c5fd",
        style: "cursor:pointer",
      });
      makeInteractive(rect, `Rack ${r.name}`, () => {
        this.drawer.show(
          r.name,
          `${r.u_height}U Rack`,
          [
            { label: "Coordinates (mm)", value: `(${r.x_mm}, ${r.y_mm})` },
            { label: "Devices", value: String(r.device_count ?? 0) },
          ],
          r.url
        );
      });
      svg.append(rect);
    }
    this.container.append(svg);
  }

  private renderOverview2D(title: string, visibleRacks: number, rooms: OverviewRoomRef[]): void {
    const svg = svgEl("svg", { viewBox: "0 0 640 320", width: "100%", height: "320" });
    const bg = this.theme === "light" ? "#f1f5f9" : "#0f172a";
    const fg = this.theme === "light" ? "#0f172a" : "#f8fafc";
    svg.append(
      svgEl("rect", { x: 0, y: 0, width: 640, height: 320, fill: bg }),
      svgEl("text", { x: 16, y: 26, fill: fg, "font-size": 14, "font-family": "sans-serif" }, `${title} — ${visibleRacks} visible racks`)
    );
    rooms.forEach((rm, idx) => {
      const rx = 20 + (idx % 4) * 150;
      const ry = 48 + Math.floor(idx / 4) * 110;
      const g = svgEl("g", { style: "cursor:pointer" });
      g.append(
        svgEl("rect", { x: rx, y: ry, width: 136, height: 90, rx: 4, fill: "#1d4ed8", stroke: "#93c5fd" }),
        svgEl("text", { x: rx + 8, y: ry + 26, fill: "#ffffff", "font-size": 11, "font-family": "sans-serif" }, rm.name)
      );
      makeInteractive(g, `Room ${rm.name}`, () => {
        this.drawer.show(rm.name, "Room Layout", [{ label: "Footprint (mm)", value: `${rm.width_mm} x ${rm.depth_mm}` }], rm.url);
      });
      svg.append(g);
    });
    this.container.append(svg);
  }

  private renderDevice2D(payload: DeviceScenePayload): void {
    const dev = payload.device;
    const svg = svgEl("svg", { viewBox: "0 0 420 140", width: 420, height: 140 });
    svg.style.display = "block";
    svg.style.margin = "24px auto";
    const g = svgEl("g", { style: "cursor:pointer" });
    g.append(
      svgEl("rect", { x: 20, y: 20, width: 380, height: 90, rx: 4, fill: dev.role_color || "#3b82f6", stroke: "#e2e8f0" }),
      svgEl("text", { x: 36, y: 70, fill: "#ffffff", "font-size": 13, "font-family": "monospace" }, `${dev.name} (${dev.manufacturer} ${dev.model})`)
    );
    makeInteractive(g, `Device ${dev.name}`, () => {
      this.drawer.show(dev.name, `Match: ${dev.match.match_method} (${dev.match.fidelity_tier})`, [
        { label: "Dimensions (mm)", value: `${dev.match.height_mm} x ${dev.match.width_mm} x ${dev.match.depth_mm}` },
      ], dev.url);
    });
    svg.append(g);
    this.container.append(svg);
  }

  private renderCableTrace2D(payload: CableTracePayload): void {
    const hops = payload.hops ?? [];
    const w = Math.max(hops.length * 160 + 40, 480);
    const svg = svgEl("svg", { viewBox: `0 0 ${w} 180`, width: "100%", height: "180" });
    const bg = this.theme === "light" ? "#f1f5f9" : "#0f172a";
    svg.append(svgEl("rect", { x: 0, y: 0, width: w, height: 180, fill: bg }));
    hops.forEach((hop, idx) => {
      const x = 20 + idx * 160;
      if (idx > 0) {
        svg.append(svgEl("line", { x1: x - 30, y1: 90, x2: x, y2: 90, stroke: "#38bdf8", "stroke-width": 3 }));
      }
      const g = svgEl("g", { style: "cursor:pointer" });
      const label = hop.redacted ? `Redacted #${hop.hop_index}` : hop.name || `Hop #${hop.hop_index}`;
      g.append(
        svgEl("rect", { x, y: 56, width: 130, height: 68, rx: 4, fill: hop.redacted ? "#64748b" : "#1d4ed8", stroke: "#93c5fd" }),
        svgEl("text", { x: x + 8, y: 94, fill: "#ffffff", "font-size": 11, "font-family": "monospace" }, label.slice(0, 18))
      );
      makeInteractive(g, label, () => {
        this.drawer.show(label, hop.redacted ? "Redacted" : hop.object_type || "Hop", [
          { label: "Rack", value: hop.redacted ? "Hidden" : hop.rack_name || "—" },
          { label: "Port", value: hop.redacted ? "Hidden" : hop.port_name || "—" },
        ]);
      });
      svg.append(g);
    });
    this.container.append(svg);
  }
}
