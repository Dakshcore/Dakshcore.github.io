import { research, site, titan } from "@/lib/content";
import { Cell, LinkCell, Merge, Row, Sheet, Table } from "../sheet";

const fcff = titan.perShare[0].value;
const close = titan.perShare[2].value;
const gap = fcff - close;
const inr = (n: number, d = 0) => n.toLocaleString("en-IN", { minimumFractionDigits: d, maximumFractionDigits: d });

const figures: { label: string; href: string; value: string; f?: string; id?: string; negative?: boolean }[] = [
  { label: "Titan, FCFF DCF value per share", href: "#titan", value: `₹${inr(fcff)}`, f: String(fcff), id: "fcff" },
  { label: "Titan, NSE close on 1 Oct 2026", href: "#titan", value: `₹${inr(close, 2)}`, f: String(close), id: "close" },
  { label: "Titan, value less price", href: "#titan", value: `(${inr(-gap, 2)})`, f: "={fcff}-{close}", negative: true },
  { label: "Senco Gold, Buy target", href: "#coverage", value: "₹449", f: "449" },
  { label: "Senco Gold, upside vs ₹317.4 close", href: "#coverage", value: "41%", f: "=ROUND(449/317.4-1,2)" },
  { label: "Valuation Report Copilot, unit tests", href: "#coverage", value: research[1].figure.value },
  { label: "Options Pricer, NIFTY options priced", href: "#coverage", value: research[2].figure.value },
];

function Bio({ className }: { className: string }) {
  return (
    <Merge className={className} inner="px-3 py-3">
      <p className="text-[15px] text-muted">
        Second-year Computer Science student at Keshav Mahavidyalaya, University of Delhi. Looking for internships
        in equity research, PMS and hedge funds, and VC/PE.
      </p>
    </Merge>
  );
}

export function Summary() {
  return (
    <Sheet id="summary" name="Summary">
      <Merge fill={false} primary className="fill-load col-span-full" inner="@container px-2 pt-3 pb-2 lg:px-3">
        <h1 className="wide text-[15cqi] leading-[0.84] text-ink">
          Daksh
          <br />
          Chaudhary
        </h1>
      </Merge>

      <div className="col-span-4 mt-6 grid grid-cols-subgrid content-start self-start lg:col-span-5">
        <Merge className="col-span-full" inner="p-3">
          <p className="semi text-[22px] leading-[36px] font-semibold text-ink lg:text-[24px]">
            I value companies in Excel and Python, and build apps in React.
          </p>
        </Merge>
        <LinkCell href="#titan" icon="down" primary className="col-span-4 lg:col-span-3">
          Read the Titan note
        </LinkCell>
        {site.resume ? (
          <LinkCell href={site.resume} icon="file" className="col-span-4 lg:col-span-2">
            Resume
          </LinkCell>
        ) : (
          <LinkCell href={site.linkedin} className="col-span-4 lg:col-span-2">
            LinkedIn
          </LinkCell>
        )}
        <Bio className="col-span-full hidden lg:block" />
      </div>

      <Table label="Key figures" className="col-span-4 mt-6 lg:col-span-6 lg:col-start-7">
        <Row>
          <Cell role="columnheader" className="head col-span-2 lg:col-span-4">
            Key figures
          </Cell>
          <Cell role="columnheader" className="head col-span-2 text-right">
            Value
          </Cell>
        </Row>
        {figures.map((r) => (
          <Row key={r.label}>
            <Cell className="col-span-2 text-[14px] lg:col-span-4 lg:truncate">
              <a href={r.href} className="hover:underline">
                {r.label}
              </a>
            </Cell>
            <Cell
              f={r.f}
              id={r.id}
              className={`col-span-2 text-right font-mono text-[14px] ${r.negative ? "text-negative" : ""}`}
            >
              {r.value}
            </Cell>
          </Row>
        ))}
      </Table>

      {/* On phones the figures come straight after the buttons, so the bio moves below them. */}
      <Bio className="col-span-4 mt-6 lg:hidden" />
    </Sheet>
  );
}
