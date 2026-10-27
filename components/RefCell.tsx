"use client";

import { useEffect, useRef } from "react";

// The 404 cell. Its formula names the missing path, read in the browser because the page is static.
export function RefCell() {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    ref.current?.setAttribute("data-f", `=INDIRECT("${window.location.pathname}")`);
  }, []);
  return (
    <div
      ref={ref}
      data-cell=""
      data-merge=""
      data-primary=""
      data-f={`=INDIRECT("/")`}
      className="box col-span-full lg:col-span-6"
    >
      <div className="flag px-3 pt-3 pb-3">
        <h1 className="wide text-[clamp(4rem,10vw,8.5rem)] leading-[0.9] text-negative">#REF!</h1>
      </div>
    </div>
  );
}
