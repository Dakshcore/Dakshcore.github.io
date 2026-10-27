"use client";

import { useEffect, useRef, useState } from "react";

const ROW = 24;

// The grey row-number gutter on the left of a sheet. Numbering restarts at 1 on every sheet.
export function RowNumbers() {
  const ref = useRef<HTMLDivElement>(null);
  const [rows, setRows] = useState(0);

  useEffect(() => {
    const sheet = ref.current?.parentElement;
    if (!sheet) return;
    const ro = new ResizeObserver(() => setRows(Math.ceil(sheet.clientHeight / ROW)));
    ro.observe(sheet);
    return () => ro.disconnect();
  }, []);

  return (
    <div
      ref={ref}
      data-rows=""
      aria-hidden
      className="absolute top-0 bottom-0 left-0 w-(--gw) overflow-hidden bg-chrome shadow-[inset_-1px_0_0_var(--line)]"
    >
      {Array.from({ length: rows }, (_, i) => (
        <span
          key={i}
          data-rn={i}
          className="flex h-6 items-center justify-center font-mono text-[11px] text-muted shadow-[inset_-1px_-1px_0_var(--line)] data-[on]:bg-chrome-2 data-[on]:font-medium data-[on]:text-accent-deep data-[on]:shadow-[inset_-2px_-1px_0_var(--accent)]"
        >
          {i + 1}
        </span>
      ))}
    </div>
  );
}
