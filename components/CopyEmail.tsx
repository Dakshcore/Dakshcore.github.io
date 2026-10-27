"use client";

import { useEffect, useRef, useState } from "react";
import { CheckIcon, CopyIcon } from "@phosphor-icons/react";

type Status = "idle" | "copied" | "failed";

// Copies the address, then tells the Workbook to draw marching ants around the email cell.
export function CopyEmail({ email, className = "" }: { email: string; className?: string }) {
  const [status, setStatus] = useState<Status>("idle");
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => () => {
    if (timer.current) clearTimeout(timer.current);
  }, []);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(email);
      setStatus("copied");
      window.dispatchEvent(new CustomEvent("sheet:copy", { detail: "email" }));
    } catch {
      setStatus("failed");
    }
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(() => setStatus("idle"), 2400);
  };

  const label = status === "copied" ? "Copied" : status === "failed" ? "Select the address" : "Copy";

  return (
    <button
      type="button"
      onClick={copy}
      data-cell=""
      className={`box flex h-12 cursor-pointer items-center justify-between gap-3 px-3 text-[15px] font-semibold transition-colors hover:bg-chrome active:bg-chrome-2 ${className}`}
    >
      <span aria-live="polite">{label}</span>
      {status === "copied" ? (
        <CheckIcon size={16} aria-hidden className="text-accent" />
      ) : (
        <CopyIcon size={16} aria-hidden />
      )}
    </button>
  );
}
