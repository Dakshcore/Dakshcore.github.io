import Image from "next/image";

/*
  Placeholder for content not supplied yet. Edit lib/content.ts to replace.
  Markers only show in `next dev`; the built site leaves the slot out.
*/

export const dev = process.env.NODE_ENV !== "production";

export function FillText({ what, className = "" }: { what: string; className?: string }) {
  if (!dev) return null;
  return (
    <span
      className={`inline-block bg-accent-soft px-1.5 font-mono text-[12px] text-accent shadow-[inset_0_0_0_1px_var(--accent)] ${className}`}
      title={`[FILL] ${what}`}
    >
      [FILL] {what}
    </span>
  );
}

export function MaybeImage({
  src,
  alt,
  hint,
  path,
  ratio,
  sizes,
  priority = false,
}: {
  src: string | null;
  alt: string;
  hint: string;
  path: string;
  ratio: string;
  sizes: string;
  priority?: boolean;
}) {
  if (src) {
    return (
      <div className="relative w-full overflow-hidden bg-chrome" style={{ aspectRatio: ratio }}>
        <Image src={src} alt={alt} fill sizes={sizes} priority={priority} className="object-cover" />
      </div>
    );
  }
  if (!dev) return null;
  return (
    <div
      className="flex w-full flex-col items-center justify-center gap-1 bg-chrome p-6 text-center shadow-[inset_0_0_0_1px_var(--line)]"
      style={{ aspectRatio: ratio }}
      role="img"
      aria-label={`Placeholder: ${hint}`}
    >
      <span className="font-mono text-[12px] text-accent">[FILL] {hint}</span>
      <span className="font-mono text-[11px] text-muted">{path}</span>
    </div>
  );
}
