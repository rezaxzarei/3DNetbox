/**
 * Safe DOM helpers & NetBox Details Drawer (STRICT textContent-only — ZERO innerHTML).
 * Prevents stored XSS from malicious NetBox device names, rack names, or custom fields,
 * and blocks protocol-relative / external open redirects.
 */

export function createEl<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className?: string,
  text?: string
): HTMLElementTagNameMap[K] {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}

export interface DetailRow {
  label: string;
  value: string;
}

export class DetailsDrawer {
  readonly element: HTMLElement;
  private readonly titleEl: HTMLElement;
  private readonly closeBtn: HTMLButtonElement;
  private readonly badgeEl: HTMLElement;
  private readonly listEl: HTMLElement;
  private readonly linkEl: HTMLAnchorElement;
  private readonly liveRegion: HTMLElement;
  private themeMode: "light" | "dark" = "dark";
  private onCloseCb?: () => void;

  constructor(onClose?: () => void) {
    this.onCloseCb = onClose;
    this.element = createEl("aside", "nb3d-drawer");
    this.element.setAttribute("aria-label", "Selected NetBox object details");
    Object.assign(this.element.style, {
      position: "absolute",
      top: "48px",
      right: "12px",
      width: "296px",
      maxHeight: "calc(100% - 64px)",
      overflowY: "auto",
      padding: "12px",
      borderRadius: "6px",
      background: "rgba(15, 23, 42, 0.92)",
      color: "#f8fafc",
      border: "1px solid #334155",
      fontFamily: "system-ui, -apple-system, sans-serif",
      fontSize: "12px",
      display: "none",
      zIndex: "10",
    });

    const headerRow = createEl("div", "nb3d-drawer-header");
    Object.assign(headerRow.style, {
      display: "flex",
      alignItems: "flex-start",
      justifyContent: "space-between",
      gap: "8px",
      marginBottom: "6px",
    });

    this.titleEl = createEl("div", "nb3d-drawer-title");
    Object.assign(this.titleEl.style, { fontWeight: "700", fontSize: "14px", wordBreak: "break-word" });

    this.closeBtn = createEl("button", "nb3d-drawer-close", "×");
    this.closeBtn.type = "button";
    this.closeBtn.setAttribute("aria-label", "Close details");
    Object.assign(this.closeBtn.style, {
      border: "1px solid #475569",
      borderRadius: "4px",
      background: "transparent",
      color: "inherit",
      cursor: "pointer",
      fontSize: "14px",
      lineHeight: "1",
      padding: "2px 6px",
      flexShrink: "0",
    });
    this.closeBtn.addEventListener("click", () => {
      this.hide();
      if (this.onCloseCb) this.onCloseCb();
    });
    headerRow.append(this.titleEl, this.closeBtn);

    this.badgeEl = createEl("span", "nb3d-match-badge");
    Object.assign(this.badgeEl.style, {
      display: "inline-block",
      padding: "2px 6px",
      borderRadius: "4px",
      background: "#1e40af",
      color: "#e0f2fe",
      fontSize: "11px",
      marginBottom: "8px",
    });

    this.listEl = createEl("dl", "nb3d-drawer-list");
    Object.assign(this.listEl.style, { margin: "0 0 10px 0" });

    this.linkEl = createEl("a", "nb3d-drawer-link", "Open in NetBox");
    Object.assign(this.linkEl.style, { color: "#38bdf8", textDecoration: "underline", display: "none" });

    this.liveRegion = createEl("div");
    this.liveRegion.setAttribute("aria-live", "polite");
    Object.assign(this.liveRegion.style, {
      position: "absolute",
      width: "1px",
      height: "1px",
      overflow: "hidden",
      clip: "rect(0, 0, 0, 0)",
    });

    this.element.append(headerRow, this.badgeEl, this.listEl, this.linkEl, this.liveRegion);
  }

  private dtColor(): string {
    return this.themeMode === "light" ? "#475569" : "#cbd5e1";
  }

  private linkColor(): string {
    return this.themeMode === "light" ? "#0369a1" : "#38bdf8";
  }

  show(title: string, badge: string, rows: DetailRow[], href?: string): void {
    this.titleEl.textContent = title;
    this.badgeEl.textContent = badge;
    this.badgeEl.style.display = badge ? "inline-block" : "none";
    this.listEl.replaceChildren();
    const labelColor = this.dtColor();
    for (const row of rows) {
      const dt = createEl("dt", undefined, row.label);
      Object.assign(dt.style, { color: labelColor, fontSize: "11px", marginTop: "6px" });
      const dd = createEl("dd", undefined, row.value);
      Object.assign(dd.style, { margin: "2px 0 0 0", wordBreak: "break-word" });
      this.listEl.append(dt, dd);
    }
    // Strict same-origin relative path only: blocks protocol-relative //evil.example and external URLs
    if (href && href.startsWith("/") && !href.startsWith("//") && !href.startsWith("/\\")) {
      this.linkEl.href = href;
      this.linkEl.style.color = this.linkColor();
      this.linkEl.style.display = "inline-block";
    } else {
      this.linkEl.removeAttribute("href");
      this.linkEl.style.display = "none";
    }
    this.element.style.display = "block";
    this.liveRegion.textContent = `Selected ${title}`;
  }

  hide(): void {
    this.element.style.display = "none";
    this.liveRegion.textContent = "Selection cleared";
  }

  applyTheme(mode: "light" | "dark"): void {
    this.themeMode = mode;
    if (mode === "light") {
      this.element.style.background = "rgba(255, 255, 255, 0.96)";
      this.element.style.color = "#0f172a";
      this.element.style.borderColor = "#cbd5e1";
      this.closeBtn.style.borderColor = "#94a3b8";
    } else {
      this.element.style.background = "rgba(15, 23, 42, 0.92)";
      this.element.style.color = "#f8fafc";
      this.element.style.borderColor = "#334155";
      this.closeBtn.style.borderColor = "#475569";
    }
    this.linkEl.style.color = this.linkColor();
    const dtColor = this.dtColor();
    for (const dt of this.listEl.querySelectorAll("dt")) {
      (dt as HTMLElement).style.color = dtColor;
    }
  }
}
