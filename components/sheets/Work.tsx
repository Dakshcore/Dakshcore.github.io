import { projects } from "@/lib/content";
import { Cell, LinkCell, Merge, Sheet } from "../sheet";
import { FillText, MaybeImage } from "../Fill";

type Link = { label: string; href: string | null };

function Links({ links, className = "" }: { links: Link[]; className?: string }) {
  return (
    <div className={`col-span-full grid grid-cols-subgrid ${className}`}>
      {links.map((l) =>
        l.href ? (
          <LinkCell key={l.label} href={l.href} className="col-span-2">
            {l.label}
          </LinkCell>
        ) : (
          <Cell role={null} key={l.label} className="col-span-2 flex h-12 items-center">
            <FillText what={`${l.label} URL`} />
          </Cell>
        ),
      )}
    </div>
  );
}

const { ironPath, naksh, clipping } = projects;
const nakshFigures = [
  { value: "28", f: "28" },
  { value: "+42%", f: "0.42" },
];

export function Work() {
  return (
    <Sheet id="work" name="Work">
      <Merge primary className="col-span-full" inner="px-3 pt-3 pb-3">
        <h2 className="wide text-[clamp(2.25rem,5.4vw,5.5rem)] leading-[0.92] text-ink">Outside the models.</h2>
      </Merge>

      <div className="col-span-full mt-6 grid grid-cols-subgrid content-start self-start lg:col-span-7">
        <Merge className="col-span-full" inner="p-3">
          <h3 className="semi text-[22px] font-bold">{ironPath.name}</h3>
          <p className="text-muted">{ironPath.summary}</p>
        </Merge>
        <div data-merge="" className="col-span-full">
          <MaybeImage
            src={ironPath.image}
            alt="Iron Path app screenshot"
            hint={ironPath.imageHint}
            path="public/media/iron-path.png"
            ratio="16 / 10"
            sizes="(min-width: 1024px) 55vw, 100vw"
          />
        </div>
        <Links links={ironPath.links} />
      </div>

      <div className="col-span-full mt-6 grid grid-cols-subgrid content-start self-start lg:col-span-5">
        <Merge className="col-span-full" inner="p-3">
          <h3 className="semi text-[22px] font-bold">{naksh.name}</h3>
          <p className="text-muted">{naksh.summary}</p>
        </Merge>
        {naksh.facts?.map((fact, i) => (
          <div key={fact} data-fill="" className="col-span-full grid grid-cols-subgrid">
            <Cell role={null}
              f={nakshFigures[i].f}
              className="col-span-1 flex items-center justify-end py-3 font-mono text-[22px] font-medium text-accent lg:col-span-1"
            >
              {nakshFigures[i].value}
            </Cell>
            <Merge fill={false} className="col-span-3 lg:col-span-4" inner="px-[6px] py-3">
              <p className="text-[15px]">{fact}</p>
            </Merge>
          </div>
        ))}
        <div data-merge="" className="col-span-full">
          <MaybeImage
            src={naksh.image}
            alt="NAKSH design work"
            hint={naksh.imageHint}
            path="public/media/naksh.jpg"
            ratio="4 / 3"
            sizes="(min-width: 1024px) 40vw, 100vw"
          />
        </div>
        <Links links={naksh.links} />
      </div>

      <div className="col-span-full mt-6 grid grid-cols-subgrid">
        <Merge className="col-span-4 lg:col-span-10" inner="p-3">
          <p>
            <span className="semi font-bold">{clipping.name}.</span>{" "}
            <span className="text-muted">{clipping.summary}</span>
          </p>
        </Merge>
        {clipping.links[0].href ? (
          <LinkCell href={clipping.links[0].href} className="col-span-2">
            Code
          </LinkCell>
        ) : (
          <Cell role={null} className="col-span-2 flex h-12 items-center">
            <FillText what="Clipping repo URL" />
          </Cell>
        )}
      </div>
    </Sheet>
  );
}
