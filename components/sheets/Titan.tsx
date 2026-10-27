import { titan } from "@/lib/content";
import { BarCell, Cell, LinkCell, Merge, Row, Sheet, Table } from "../sheet";
import { FillText, MaybeImage, dev } from "../Fill";
import { DcfSheet } from "../DcfSheet";

const max = Math.max(...titan.perShare.map((p) => p.value));
const inr = (n: number) =>
  `₹${n.toLocaleString("en-IN", { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 })}`;

const meta = [
  ["Company", titan.company],
  ["Ticker", titan.ticker],
  ["Built in", titan.tool],
  ["Dates", titan.dates],
];

export function Titan() {
  return (
    <Sheet id="titan" name="Titan">
      <Merge primary className="col-span-full lg:col-span-8" inner="px-3 pt-3 pb-3">
        <h2 className="wide text-[clamp(2.25rem,5.4vw,5.5rem)] leading-[0.92] text-ink">
          Titan Company, valued from a blank workbook.
        </h2>
      </Merge>

      <Table label="About this model" className="col-span-full mt-6 lg:col-span-4 lg:col-start-9 lg:mt-0">
        {meta.map(([k, v]) => (
          <Row key={k}>
            <Cell className="head col-span-1 text-[13px]">{k}</Cell>
            <Cell className="col-span-3 truncate text-[14px]">{v}</Cell>
          </Row>
        ))}
      </Table>

      <Merge className="col-span-full mt-6 lg:col-span-5" inner="p-3">
        <p className="max-w-[60ch]">
          An FCFF DCF and a discounted-earnings model of Titan Company (NSE: TITAN) over FY27 to FY42, in Excel
          and Python, plus trading comps against listed jewellery peers. I started it with zero Excel experience.
        </p>
      </Merge>
      <Merge className="col-span-full lg:col-span-5 lg:col-start-7 lg:mt-6" inner="p-3">
        <p className="max-w-[60ch]">
          Both models land below the market price. To justify it, Titan needs a 14.6% EBIT margin against a 9.5%
          average, because growth ties up gold inventory and only 46% of after-tax operating profit becomes free
          cash flow. It trades at 51.4x EV/EBITDA against a 19.6x peer median.
        </p>
      </Merge>

      <div className="col-span-full mt-12 grid grid-cols-subgrid content-start self-start lg:col-span-5">
        <Table label="Value per share against price" className="col-span-full">
          <Row>
            <Cell role="columnheader" className="head col-span-2 lg:col-span-2">
              Per share
            </Cell>
            <Cell role="columnheader" className="head col-span-2 text-right lg:col-span-3">
              ₹
            </Cell>
          </Row>
          {titan.perShare.map((p) => (
            <Row key={p.label}>
              <Cell className={`col-span-2 text-[14px] lg:col-span-2 ${p.kind === "price" ? "font-semibold" : ""}`}>
                {p.label}
              </Cell>
              <BarCell value={p.value} max={max} shown={inr(p.value)} f={String(p.value)} className="col-span-2 lg:col-span-3" />
            </Row>
          ))}
        </Table>

        <Table label="EBIT margin" className="col-span-full mt-6">
          <Row>
            <Cell role="columnheader" className="head col-span-2 lg:col-span-2">
              EBIT margin
            </Cell>
            <Cell role="columnheader" className="head col-span-2 text-right lg:col-span-3">
              %
            </Cell>
          </Row>
          <Row>
            <Cell className="col-span-2 text-[14px] lg:col-span-2">Average</Cell>
            <BarCell value={titan.margin.average} max={titan.margin.needed} shown={`${titan.margin.average}%`} f={String(titan.margin.average / 100)} className="col-span-2 lg:col-span-3" />
          </Row>
          <Row>
            <Cell className="col-span-2 text-[14px] font-semibold lg:col-span-2">What the price needs</Cell>
            <BarCell value={titan.margin.needed} max={titan.margin.needed} shown={`${titan.margin.needed}%`} f={String(titan.margin.needed / 100)} className="col-span-2 lg:col-span-3" />
          </Row>
        </Table>

        <Cell role={null} className="col-span-full text-[13px] text-muted">
          Price: NSE close, 1 Oct 2026. Values: my models.
        </Cell>

        <div className="col-span-full mt-6 grid grid-cols-subgrid">
          {titan.modelFile ? (
            <LinkCell href={titan.modelFile} icon="file" primary className="col-span-2 lg:col-span-3">
              Download the model
            </LinkCell>
          ) : (
            <Cell role={null} className="col-span-2 flex h-12 items-center lg:col-span-3">
              <FillText what="titan.modelFile" />
            </Cell>
          )}
          <LinkCell href={titan.repo} className="col-span-2">
            GitHub
          </LinkCell>
        </div>

        {(titan.screenshot || dev) && (
          <div data-merge="" className="col-span-full mt-6">
          <MaybeImage
            src={titan.screenshot}
            alt="Output sheet of the Titan DCF model"
            hint="Titan model screenshot, 16:10"
            path="public/media/titan-dcf.png"
            ratio="16 / 10"
            sizes="(min-width: 1024px) 40vw, 100vw"
          />
          </div>
        )}
      </div>

      <DcfSheet />
    </Sheet>
  );
}
