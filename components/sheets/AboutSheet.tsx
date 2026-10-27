import { about, toolkit } from "@/lib/content";
import { Cell, Merge, Row, Sheet, Table } from "../sheet";
import { MaybeImage, dev } from "../Fill";

const keyData = [
  ["Degree", about.degree],
  ["College", about.college],
  ["Year", about.year],
  ["Based in", about.base],
  ["Seeking", about.seeking],
];

export function AboutSheet() {
  return (
    <Sheet id="about" name="About">
      <Merge primary className="col-span-full" inner="px-3 pt-3 pb-3">
        <h2 className="wide text-[clamp(2.25rem,5.4vw,5.5rem)] leading-[0.92] text-ink">About</h2>
      </Merge>

      <div className="col-span-full mt-6 grid grid-cols-subgrid content-start self-start lg:col-span-7">
        <Merge className="col-span-full" inner="p-3">
          <div className="flex max-w-[62ch] flex-col gap-6">
            <p className="semi text-[20px] leading-[30px] font-semibold">
              The Titan DCF was my first Excel model. Since then I have written a coverage report on Senco Gold and
              built tools for valuation and option pricing in Python.
            </p>
            <p>
              Outside finance, I am PR Head of NAKSH, my college&apos;s fashion society, and I build apps like Iron
              Path.
            </p>
          </div>
        </Merge>
        <Table label="Key data" className="col-span-full mt-6">
          {keyData.map(([k, v]) => (
            <Row key={k}>
              <Cell className="head col-span-1 text-[13px] lg:col-span-2">{k}</Cell>
              <Cell className="col-span-3 text-[14px] lg:col-span-5">{v}</Cell>
            </Row>
          ))}
        </Table>
      </div>

      {(about.portrait || dev) && (
        <div data-merge="" className="col-span-full mt-6 self-start lg:col-span-4 lg:col-start-9">
          <MaybeImage
            src={about.portrait}
            alt="Daksh Chaudhary"
            hint="Portrait, 4:5"
            path="public/media/portrait.jpg"
            ratio="4 / 5"
            sizes="(min-width: 1024px) 30vw, 100vw"
          />
        </div>
      )}

      <div role="table" aria-label="Toolkit" data-fill="" className="col-span-full mt-12 grid grid-cols-subgrid">
        <Row>
          <Cell role="columnheader" className="head col-span-full">
            Toolkit
          </Cell>
        </Row>
        <Row>
          {toolkit.map((t) => (
            <Cell key={t} className="col-span-1 flex h-12 items-center truncate text-[14px]">
              {t}
            </Cell>
          ))}
        </Row>
      </div>
    </Sheet>
  );
}
