import type { ReactNode } from "react";
import { ArrowDownIcon, ArrowLeftIcon, ArrowUpRightIcon, FileArrowDownIcon } from "@phosphor-icons/react/ssr";
import { RowNumbers } from "./RowNumbers";

/*
  Building blocks of the workbook. Everything sits on the sheet grid (.sheet-grid): 4 columns on phones,
  12 from 1024px, 24px rows. Anything marked data-cell can be selected; the Workbook reads these attributes:

  data-f        formula for the formula bar. {id} is replaced by the address of [data-id="id"].
                Without it the bar shows the cell's text, or =HYPERLINK(...) for a link.
  data-id       target for {id} references
  data-name     named range, shown in the Name Box instead of the address
  data-primary  where the selection rests when this sheet is in view
  data-merge    merged range; its height is snapped to whole rows
  data-fill     fills down row by row when it scrolls into view
*/

type CellProps = {
  children?: ReactNode;
  className?: string;
  f?: string;
  id?: string;
  name?: string;
  primary?: boolean;
};

const cellData = ({ f, id, name, primary }: CellProps) => ({
  "data-cell": "",
  "data-f": f,
  "data-id": id,
  "data-name": name,
  "data-primary": primary ? "" : undefined,
});

export function Sheet({ id, name, children }: { id: string; name: string; children: ReactNode }) {
  return (
    <section id={id} data-sheet={name} className="sheet relative pl-(--gw)">
      <RowNumbers />
      <div data-grid className="sheet-grid pt-6 pb-12">
        {children}
      </div>
    </section>
  );
}

export function Merge({
  children,
  className = "",
  inner = "p-3",
  fill = true,
  role,
  ...p
}: CellProps & { inner?: string; fill?: boolean; role?: string }) {
  return (
    <div {...cellData(p)} role={role} data-merge="" data-fill={fill ? "" : undefined} className={`box ${className}`}>
      <div className={inner}>{children}</div>
    </div>
  );
}

// role={null} for a cell that stands outside a table row.
export function Cell({ children, className = "", role = "cell", ...p }: CellProps & { role?: string | null }) {
  return (
    <div {...cellData(p)} role={role ?? undefined} className={`box cell ${className}`}>
      {children}
    </div>
  );
}

export function Head({ children, className = "" }: { children?: ReactNode; className?: string }) {
  return (
    <div data-cell="" role="columnheader" className={`head cell ${className}`}>
      {children}
    </div>
  );
}

export function Row({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <div role="row" className={`col-span-full grid grid-cols-subgrid ${className}`}>
      {children}
    </div>
  );
}

export function Table({ label, className = "", children }: { label: string; className?: string; children: ReactNode }) {
  return (
    <div role="table" aria-label={label} data-fill="" className={`grid grid-cols-subgrid content-start self-start ${className}`}>
      {children}
    </div>
  );
}

const icons = { down: ArrowDownIcon, back: ArrowLeftIcon, out: ArrowUpRightIcon, file: FileArrowDownIcon };
const travel = {
  down: "group-hover:translate-y-0.5",
  back: "group-hover:-translate-x-0.5",
  out: "group-hover:translate-x-0.5 group-hover:-translate-y-0.5",
  file: "group-hover:translate-y-0.5",
};

// A two-row cell that works as a button. The arrow travels along its direction on hover.
export function LinkCell({
  href,
  children,
  icon = "out",
  primary = false,
  className = "",
  ...p
}: CellProps & { href: string; icon?: keyof typeof icons; primary?: boolean }) {
  const Icon = icons[icon];
  const external = icon === "out";
  return (
    <a
      href={href}
      {...cellData(p)}
      target={external ? "_blank" : undefined}
      rel={external ? "noopener noreferrer" : undefined}
      download={icon === "file" || undefined}
      className={`group flex h-12 items-center justify-between gap-3 px-3 text-[15px] font-semibold transition-colors ${
        primary ? "bg-accent text-accent-ink hover:bg-accent-deep active:bg-[#0a5a2e]" : "box hover:bg-chrome active:bg-chrome-2"
      } ${className}`}
    >
      <span>{children}</span>
      <Icon
        size={16}
        aria-hidden
        className={`shrink-0 motion-safe:transition-transform motion-safe:duration-200 motion-safe:ease-out ${travel[icon]}`}
      />
    </a>
  );
}

// An in-cell data bar, drawn behind a right-aligned value.
export function BarCell({
  value,
  max,
  shown,
  f,
  className = "",
}: {
  value: number;
  max: number;
  shown: string;
  f?: string;
  className?: string;
}) {
  return (
    <Cell f={f} className={`relative text-right font-mono text-[14px] ${className}`}>
      <span
        data-bar=""
        aria-hidden
        className="absolute inset-y-[4px] left-[4px] bg-bar"
        style={{ width: `calc(${(value / max) * 100}% - 8px)` }}
      />
      <span className="relative">{shown}</span>
    </Cell>
  );
}
