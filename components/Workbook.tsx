"use client";

import { useEffect, useRef, useState } from "react";
import gsap from "gsap";
import { site } from "@/lib/content";

/*
  The spreadsheet chrome around the sheets: title row, formula bar, column headers, sheet tabs and
  status bar, plus the one selection rectangle that moves to whatever cell is pointed at or focused.
  Cells are found by [data-cell]; see components/sheet.tsx for the attributes.
*/

const LETTERS = "ABCDEFGHIJKL";
const ROW = 24;
const COPY_MSG = "Select destination and press ENTER or choose Paste";

type Span = { c0: number; c1: number; r0: number; r1: number; sheet: HTMLElement };

const clamp = (n: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, n));

function spanOf(el: HTMLElement): Span | null {
  const sheet = el.closest<HTMLElement>("[data-sheet]");
  const grid = sheet?.querySelector<HTMLElement>(":scope > [data-grid]");
  const rows = sheet?.querySelector<HTMLElement>(":scope > [data-rows]");
  if (!sheet || !grid || !rows) return null;
  const g = grid.getBoundingClientRect();
  const top = rows.getBoundingClientRect().top;
  const r = el.getBoundingClientRect();
  const cols = getComputedStyle(grid).gridTemplateColumns.split(" ").length;
  const cw = g.width / cols;
  const c0 = clamp(Math.round((r.left - g.left) / cw), 0, cols - 1);
  const c1 = clamp(Math.round((r.right - g.left) / cw) - 1, c0, cols - 1);
  const r0 = Math.max(0, Math.round((r.top - top) / ROW));
  const r1 = Math.max(r0, Math.round((r.bottom - top) / ROW) - 1);
  return { c0, c1, r0, r1, sheet };
}

const addressOf = (el: HTMLElement) => {
  const s = spanOf(el);
  return s ? `${LETTERS[s.c0]}${s.r0 + 1}` : "";
};

const text = (el: HTMLElement) => el.innerText.replace(/\s+/g, " ").trim();

function formulaOf(el: HTMLElement) {
  const f = el.dataset.f;
  if (f) {
    return f.replace(/\{([\w-]+)\}/g, (_, id: string) => {
      const ref = document.querySelector<HTMLElement>(`[data-id="${id}"]`);
      return ref ? addressOf(ref) : "#REF!";
    });
  }
  const links = el.querySelectorAll("a");
  const a = el instanceof HTMLAnchorElement ? el : links.length === 1 ? links[0] : null;
  if (a) return `=HYPERLINK("${a.getAttribute("href")}","${text(a)}")`;
  return text(el);
}

export function Workbook({ sheets }: { sheets: { id: string; name: string }[] }) {
  const sel = useRef<HTMLDivElement>(null);
  const ants = useRef<HTMLDivElement>(null);
  const current = useRef<HTMLElement | null>(null);
  const copied = useRef<HTMLElement | null>(null);
  const [name, setName] = useState("A2");
  const [formula, setFormula] = useState("Daksh Chaudhary");
  const [cols, setCols] = useState<[number, number] | null>(null);
  const [active, setActive] = useState(sheets[0]?.id);
  const [status, setStatus] = useState<string | null>(null);

  useEffect(() => {
    const box = sel.current!;
    const antsBox = ants.current!;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
    let shown = false;
    let lit: HTMLElement[] = [];
    let clearCopy: ReturnType<typeof setTimeout> | undefined;

    const rect = (el: HTMLElement) => {
      const r = el.getBoundingClientRect();
      return { x: r.left + window.scrollX - 1, y: r.top + window.scrollY - 1, width: r.width + 2, height: r.height + 2 };
    };

    const place = (el: HTMLElement, instant = false) => {
      const to = rect(el);
      if (instant || !shown || reduce.matches) {
        gsap.set(box, { ...to, opacity: 1 });
        shown = true;
      } else {
        gsap.to(box, { ...to, duration: 0.16, ease: "power3.out", overwrite: true });
      }
    };

    const select = (el: HTMLElement, instant = false) => {
      if (el === current.current && !instant) return;
      current.current = el;
      const s = spanOf(el);
      if (!s) return;
      place(el, instant);
      setName(el.dataset.name ?? `${LETTERS[s.c0]}${s.r0 + 1}`);
      setFormula(formulaOf(el));
      setCols([s.c0, s.c1]);
      lit.forEach((n) => n.removeAttribute("data-on"));
      lit = Array.from(s.sheet.querySelectorAll<HTMLElement>("[data-rn]")).filter((n) => {
        const i = Number(n.dataset.rn);
        return i >= s.r0 && i <= s.r1;
      });
      lit.forEach((n) => n.setAttribute("data-on", ""));
    };

    // Pointer moves glide; keyboard focus jumps, as Tab is pressed too often to wait on a tween.
    const fromEvent = (e: Event) => {
      const el = (e.target as Element | null)?.closest<HTMLElement>("[data-cell]");
      if (el) select(el, e.type === "focusin");
    };

    const endCopy = () => {
      copied.current = null;
      gsap.set(antsBox, { opacity: 0 });
      setStatus(null);
    };

    const onCopy = (e: Event) => {
      const el = document.querySelector<HTMLElement>(`[data-id="${(e as CustomEvent<string>).detail}"]`);
      if (!el) return;
      copied.current = el;
      gsap.set(antsBox, { ...rect(el), opacity: 1 });
      setStatus(COPY_MSG);
      clearTimeout(clearCopy);
      clearCopy = setTimeout(endCopy, 8000);
    };

    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape" && copied.current) endCopy();
    };

    // The sheet crossing the middle of the viewport is the active tab. If the selection is on
    // another sheet, it moves to this sheet's main cell.
    const io = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          const sheet = entry.target as HTMLElement;
          setActive(sheet.id);
          if (!current.current || !sheet.contains(current.current)) {
            const primary = sheet.querySelector<HTMLElement>("[data-primary]");
            if (primary) select(primary);
          }
        }
      },
      { rootMargin: "-45% 0px -50% 0px" },
    );
    document.querySelectorAll("[data-sheet]").forEach((s) => io.observe(s));

    // Merged ranges grow to whole rows so nothing below them sits off the 24px grid.
    const snap = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const inner = entry.target as HTMLElement;
        const box = inner.parentElement;
        if (box) box.style.minHeight = `${Math.ceil(inner.offsetHeight / ROW) * ROW}px`;
      }
    });
    document.querySelectorAll("[data-merge] > :first-child").forEach((n) => snap.observe(n));

    // Layout changes (fonts, wraps, resizes) move cells; keep the selection and the ants on them.
    const relayout = new ResizeObserver(() => {
      if (current.current) select(current.current, true);
      if (copied.current) gsap.set(antsBox, rect(copied.current));
    });
    relayout.observe(document.body);

    document.fonts.ready.then(() => {
      const first = document.querySelector<HTMLElement>("[data-primary]");
      if (first && !current.current) select(first, true);
    });

    document.addEventListener("pointerover", fromEvent);
    document.addEventListener("focusin", fromEvent);
    window.addEventListener("sheet:copy", onCopy);
    window.addEventListener("keydown", onKey);
    return () => {
      io.disconnect();
      snap.disconnect();
      relayout.disconnect();
      clearTimeout(clearCopy);
      document.removeEventListener("pointerover", fromEvent);
      document.removeEventListener("focusin", fromEvent);
      window.removeEventListener("sheet:copy", onCopy);
      window.removeEventListener("keydown", onKey);
    };
  }, []);

  return (
    <>
      <header className="fixed inset-x-0 top-0 bg-chrome" style={{ zIndex: "var(--z-chrome)" }}>
        <div className="hidden h-10 items-center gap-3 pr-2 pl-3 shadow-[inset_0_-1px_0_var(--line)] lg:flex">
          <Logo />
          <span className="font-mono text-[13px] text-ink">Daksh_Chaudhary.xlsx</span>
          <nav aria-label="Quick links" className="ml-auto flex h-full items-center gap-1">
            {site.resume && (
              <a
                href={site.resume}
                download
                className="flex h-7 items-center px-3 text-[13px] font-semibold text-ink transition-colors hover:bg-chrome-2 active:bg-line"
              >
                Resume
              </a>
            )}
            <a
              href={`mailto:${site.email}`}
              className="flex h-7 items-center bg-accent px-3 text-[13px] font-semibold text-accent-ink transition-colors hover:bg-accent-deep active:bg-[#0a5a2e]"
            >
              Email me
            </a>
          </nav>
        </div>

        <div className="flex h-10 items-stretch bg-ground shadow-[inset_0_-1px_0_var(--line)] lg:h-8">
          <div aria-hidden className="flex min-w-0 flex-1 items-stretch">
          <div className="flex w-[76px] shrink-0 items-center px-2 font-mono text-[13px] shadow-[inset_-1px_0_0_var(--line)] lg:w-[120px]">
            <span className="truncate">{name}</span>
          </div>
          <div className="flex w-10 shrink-0 items-center justify-center font-mono text-[13px] text-muted italic shadow-[inset_-1px_0_0_var(--line)]">
            fx
          </div>
          <div className="flex min-w-0 flex-1 items-center px-2 font-mono text-[13px]">
            <span className="truncate">{formula}</span>
            <span className="caret shrink-0" />
          </div>
          </div>
          <a
            href={`mailto:${site.email}`}
            className="flex shrink-0 items-center bg-accent px-3 text-[13px] font-semibold text-accent-ink active:bg-[#0a5a2e] lg:hidden"
          >
            Email me
          </a>
        </div>

        <div aria-hidden className="flex h-6 shadow-[inset_0_-1px_0_var(--line)]">
          <div className="w-(--gw) shrink-0 shadow-[inset_-1px_0_0_var(--line)]">
            <svg viewBox="0 0 10 10" className="ml-auto block size-full p-1.5 text-line">
              <path d="M10 0V10H0Z" fill="currentColor" />
            </svg>
          </div>
          <div className="grid flex-1 grid-cols-4 lg:grid-cols-12">
            {LETTERS.split("").map((l, i) => {
              const on = cols !== null && i >= cols[0] && i <= cols[1];
              return (
                <span
                  key={l}
                  className={`items-center justify-center font-mono text-[11px] shadow-[inset_-1px_0_0_var(--line)] ${
                    i >= 4 ? "hidden lg:flex" : "flex"
                  } ${on ? "bg-chrome-2 font-medium text-accent-deep shadow-[inset_-1px_-2px_0_var(--accent)]" : "text-muted"}`}
                >
                  {l}
                </span>
              );
            })}
          </div>
        </div>
      </header>

      <div
        ref={sel}
        aria-hidden
        className="pointer-events-none absolute top-0 left-0 border-2 border-accent opacity-0"
        style={{ zIndex: "var(--z-sel)" }}
      >
        <span className="absolute -right-[5px] -bottom-[5px] size-[8px] border border-ground bg-accent" />
      </div>
      <div
        ref={ants}
        aria-hidden
        className="ants pointer-events-none absolute top-0 left-0 opacity-0"
        style={{ zIndex: "var(--z-sel)" }}
      />

      {status && (
        <div
          aria-hidden
          className="fixed inset-x-0 bottom-(--bottom) flex h-8 items-center bg-ink px-3 text-[13px] text-ground lg:hidden"
          style={{ zIndex: "var(--z-chrome)" }}
        >
          {status}
        </div>
      )}

      <nav
        aria-label="Sheets"
        className="fixed inset-x-0 bottom-0 flex h-(--bottom) items-stretch bg-chrome shadow-[inset_0_1px_0_var(--line)]"
        style={{ zIndex: "var(--z-chrome)" }}
      >
        <ul className="flex min-w-0 overflow-x-auto [scrollbar-width:none]">
          {sheets.map((s) => {
            const on = s.id === active;
            return (
              <li key={s.id} className="flex">
                <a
                  href={`#${s.id}`}
                  aria-current={on ? "true" : undefined}
                  className={`group relative flex items-center px-2 text-[13px] whitespace-nowrap shadow-[inset_-1px_0_0_var(--line)] transition-colors lg:px-4 ${
                    on ? "bg-ground font-semibold text-accent" : "text-ink hover:bg-chrome-2"
                  }`}
                >
                  {s.name}
                  <span
                    aria-hidden
                    className={`absolute inset-x-2 bottom-0 h-[3px] origin-left bg-accent motion-safe:transition-transform motion-safe:duration-200 motion-safe:ease-out ${
                      on ? "scale-x-100" : "scale-x-0 group-hover:scale-x-50"
                    }`}
                  />
                </a>
              </li>
            );
          })}
        </ul>
        <p role="status" className="ml-auto hidden items-center px-3 text-[13px] whitespace-nowrap text-muted lg:flex">
          {status ?? "Ready"}
        </p>
        <span role="status" className="sr-only lg:hidden">
          {status ?? ""}
        </span>
      </nav>
    </>
  );
}

function Logo() {
  return (
    <svg viewBox="0 0 16 16" aria-hidden className="size-4">
      <rect width="16" height="16" fill="var(--accent)" />
      <path d="M0 5.5H16M0 10.5H16M5.5 0V16M10.5 0V16" stroke="#fff" strokeWidth="1" />
      <rect x="5.5" y="5.5" width="5" height="5" fill="none" stroke="#fff" strokeWidth="1.6" />
    </svg>
  );
}
