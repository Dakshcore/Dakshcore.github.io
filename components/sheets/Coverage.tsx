import { research } from "@/lib/content";
import { Cell, Merge, Row, Sheet } from "../sheet";
import { ArrowUpRightIcon } from "@phosphor-icons/react/ssr";

export function Coverage() {
  return (
    <Sheet id="coverage" name="Coverage">
      <Merge primary className="col-span-full lg:col-span-8" inner="px-3 pt-3 pb-3">
        <h2 className="wide text-[clamp(2.25rem,5.4vw,5.5rem)] leading-[0.92] text-ink">
          More valuation work, all in Python.
        </h2>
      </Merge>

      <div role="table" aria-label="Coverage and tools" className="col-span-full mt-6 grid grid-cols-subgrid">
        <Row className="hidden lg:grid">
          <Cell role="columnheader" className="head col-span-4">Name</Cell>
          <Cell role="columnheader" className="head col-span-2 text-right">Key figure</Cell>
          <Cell role="columnheader" className="head col-span-4">Type</Cell>
          <Cell role="columnheader" className="head col-span-1">Date</Cell>
          <Cell role="columnheader" className="head col-span-1">Code</Cell>
        </Row>

        {research.map((r) => (
          <div key={r.name} data-fill="" role="rowgroup" className="col-span-full mt-6 grid grid-cols-subgrid lg:mt-0">
            <Row>
              <Cell role="rowheader" className="semi col-span-4 flex items-center bg-chrome py-3 text-[17px] font-bold lg:bg-ground">
                {r.name}
              </Cell>
              <Cell className="col-span-2 flex items-center justify-between gap-2 py-3 lg:justify-end">
                {/* On phones the label sits beside its figure; from lg it has its own cell below. */}
                <span className="text-[13px] leading-4 text-ink/75 lg:hidden">{r.figure.label}</span>
                <span className="font-mono text-[17px] font-medium">{r.figure.value}</span>
              </Cell>
              <Cell className="col-span-4 hidden items-center py-3 text-[14px] text-muted lg:flex">{r.kind}</Cell>
              <Cell className="col-span-1 flex items-center py-3 font-mono text-[13px] text-muted">{r.date}</Cell>
              <div role="cell" className="col-span-1 flex">
                <a
                  href={r.repo}
                  target="_blank"
                  rel="noopener noreferrer"
                  data-cell=""
                  className="box group flex flex-1 items-center justify-between gap-1 px-[6px] py-3 text-[14px] font-semibold transition-colors hover:bg-chrome active:bg-chrome-2"
                >
                  <span>Code</span>
                  <ArrowUpRightIcon
                    size={14}
                    aria-hidden
                    className="motion-safe:transition-transform motion-safe:duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5"
                  />
                </a>
              </div>
            </Row>
            <Row>
              <Cell className="col-span-4 text-[14px] text-muted lg:hidden">{r.kind}</Cell>
              <Cell className="col-span-4 order-3 text-[14px] text-ink/75 lg:order-none">{r.stack}</Cell>
              <Cell className="hidden text-[14px] text-ink/75 lg:col-span-2 lg:block lg:text-right">{r.figure.label}</Cell>
              <Merge role="cell" fill={false} className="col-span-4 lg:col-span-6" inner="px-3 pb-3 lg:px-[6px]">
                <ul className="flex flex-col gap-3">
                  {r.points.map((p) => (
                    <li key={p} className="max-w-[72ch] text-[15px]">
                      {p}
                    </li>
                  ))}
                </ul>
              </Merge>
            </Row>
          </div>
        ))}
      </div>
    </Sheet>
  );
}
