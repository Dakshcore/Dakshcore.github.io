import { site } from "@/lib/content";
import { CopyEmail } from "../CopyEmail";
import { LinkCell, Merge, Sheet } from "../sheet";

export function ContactSheet() {
  return (
    <Sheet id="contact" name="Contact">
      <Merge primary className="col-span-full lg:col-span-10" inner="px-3 pt-3 pb-3">
        <h2 className="wide text-[clamp(2.75rem,7.4vw,6rem)] leading-[0.9] text-ink">
          Looking for an analyst intern?
        </h2>
      </Merge>

      <div className="col-span-full mt-6 grid grid-cols-subgrid">
        <a
          href={`mailto:${site.email}`}
          data-cell=""
          data-id="email"
          className="box col-span-4 flex h-12 items-center truncate px-3 font-mono text-[15px] font-medium text-accent hover:underline lg:col-span-6 lg:text-[18px]"
        >
          {site.email}
        </a>
        <CopyEmail email={site.email} className="col-span-2" />
        <LinkCell href={site.linkedin} className="col-span-2 lg:col-start-1">
          LinkedIn
        </LinkCell>
        <LinkCell href={site.github} className="col-span-2">
          GitHub
        </LinkCell>
        {site.resume && (
          <LinkCell href={site.resume} icon="file" className="col-span-2">
            Resume
          </LinkCell>
        )}
      </div>

      <Merge className="col-span-full mt-12 lg:col-span-8" inner="px-3 py-3">
        <p className="text-[13px] text-muted">
          Prices are NSE closes on the dates shown. Valuations come from my own models. Nothing here is investment
          advice.
        </p>
        <p className="font-mono text-[12px] text-muted">© {new Date().getFullYear()} Daksh Chaudhary</p>
      </Merge>
    </Sheet>
  );
}
