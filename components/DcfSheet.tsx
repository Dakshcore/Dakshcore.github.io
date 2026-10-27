"use client";

import { useId, useState } from "react";
import { Cell, Merge, Row } from "./sheet";

/*
  A working five-year DCF with illustrative inputs, laid out as a sheet. Base-year free cash flow is
  indexed to 100, so nothing here is a claim about any real company. Inputs are blue, as in a model.
*/

const YEARS = 5;
const SCALE = 100 * Math.pow(1.25, YEARS); // tallest possible year-5 cash flow at max growth

function dcf(growth: number, wacc: number, tg: number) {
  const g = growth / 100;
  const w = wacc / 100;
  const t = tg / 100;
  const rows = Array.from({ length: YEARS }, (_, i) => {
    const year = i + 1;
    const fcf = 100 * Math.pow(1 + g, year);
    const df = 1 / Math.pow(1 + w, year);
    return { year, fcf, df, pv: fcf * df };
  });
  const explicit = rows.reduce((s, r) => s + r.pv, 0);
  const terminal = (rows[YEARS - 1].fcf * (1 + t)) / (w - t);
  const terminalPv = terminal / Math.pow(1 + w, YEARS);
  const ev = explicit + terminalPv;
  return { rows, explicit, terminalPv, ev, tvShare: terminalPv / ev };
}

const pct = (n: number) => `${Number(n.toFixed(2))}%`;
const num = (n: number, d = 1) => n.toLocaleString("en-IN", { minimumFractionDigits: d, maximumFractionDigits: d });

const bar = "absolute inset-y-[4px] left-[4px] origin-left motion-safe:transition-transform motion-safe:duration-300 motion-safe:ease-out";

function Input({
  label,
  name,
  value,
  min,
  max,
  step,
  onChange,
}: {
  label: string;
  name: string;
  value: number;
  min: number;
  max: number;
  step: number;
  onChange: (v: number) => void;
}) {
  const id = useId();
  return (
    <Row>
      <Cell className="col-span-3 text-[14px] lg:col-span-3">
        <label htmlFor={id}>{label}</label>
      </Cell>
      <Cell name={name} f={String(value / 100)} className="col-span-1 text-right font-mono text-[14px] text-input">
        {pct(value)}
      </Cell>
      <Cell className="col-span-4 flex items-center lg:col-span-2">
        <input
          id={id}
          type="range"
          min={min}
          max={max}
          step={step}
          value={value}
          aria-valuetext={`${Number(value.toFixed(2))} percent`}
          onChange={(e) => onChange(Number(e.target.value))}
          className="h-6 w-full cursor-pointer"
        />
      </Cell>
    </Row>
  );
}

export function DcfSheet() {
  const [growth, setGrowth] = useState(15);
  const [wacc, setWacc] = useState(12);
  const [tg, setTg] = useState(5);
  const { rows, explicit, terminalPv, ev, tvShare } = dcf(growth, wacc, tg);

  return (
    <div
      role="group"
      aria-label="Interactive discounted cash flow example"
      className="col-span-full mt-12 grid grid-cols-subgrid content-start self-start lg:col-span-6 lg:col-start-7"
    >
      <Merge className="col-span-full" inner="p-3">
        <h3 className="semi text-[22px] font-bold text-ink">Try the DCF</h3>
        <p className="text-[15px] text-muted">
          The math behind my Titan model. Illustrative inputs, base-year cash flow set to 100.
        </p>
      </Merge>

      <div role="table" aria-label="Inputs" className="col-span-full mt-6 grid grid-cols-subgrid">
        <Input label="Cash flow growth, years 1 to 5" name="Growth" value={growth} min={0} max={25} step={0.5} onChange={setGrowth} />
        <Input label="WACC" name="WACC" value={wacc} min={8} max={16} step={0.25} onChange={setWacc} />
        <Input label="Terminal growth" name="TG" value={tg} min={2} max={7} step={0.25} onChange={setTg} />
      </div>

      <div role="table" aria-label="Projection" className="col-span-full mt-6 grid grid-cols-subgrid">
        <Row>
          <Cell role="columnheader" className="head col-span-1">Year</Cell>
          <Cell role="columnheader" className="head col-span-1 text-right lg:col-span-2">Cash flow</Cell>
          <Cell role="columnheader" className="head col-span-1 text-right">
            <span className="lg:hidden">DF</span>
            <span className="hidden lg:inline">Discount</span>
          </Cell>
          <Cell role="columnheader" className="head col-span-1 text-right lg:col-span-2">Value today</Cell>
        </Row>
        {rows.map((r) => (
          <Row key={r.year}>
            <Cell id={`dcf-y${r.year}`} f={String(r.year)} className="col-span-1 font-mono text-[14px]">
              {r.year}
            </Cell>
            <Cell
              id={`dcf-f${r.year}`}
              f={`=100*(1+Growth)^{dcf-y${r.year}}`}
              className="relative col-span-1 text-right font-mono text-[14px] lg:col-span-2"
            >
              <span aria-hidden className={`${bar} w-[calc(100%-8px)] bg-bar`} style={{ transform: `scaleX(${r.fcf / SCALE})` }} />
              <span className="relative">{num(r.fcf)}</span>
            </Cell>
            <Cell
              id={`dcf-d${r.year}`}
              f={`=1/(1+WACC)^{dcf-y${r.year}}`}
              className="col-span-1 text-right font-mono text-[14px]"
            >
              {num(r.df, 3)}
            </Cell>
            <Cell
              id={`dcf-p${r.year}`}
              f={`={dcf-f${r.year}}*{dcf-d${r.year}}`}
              className="relative col-span-1 text-right font-mono text-[14px] lg:col-span-2"
            >
              <span aria-hidden className={`${bar} w-[calc(100%-8px)] bg-bar`} style={{ transform: `scaleX(${r.pv / SCALE})` }} />
              <span className="relative">{num(r.pv)}</span>
            </Cell>
          </Row>
        ))}
      </div>

      <div role="table" aria-label="Result" className="col-span-full mt-6 grid grid-cols-subgrid">
        <Row>
          <Cell className="col-span-3 text-[14px] lg:col-span-4">Value today, years 1 to 5</Cell>
          <Cell id="dcf-sum" f="=SUM({dcf-p1}:{dcf-p5})" className="col-span-1 text-right font-mono text-[14px] lg:col-span-2">
            {num(explicit)}
          </Cell>
        </Row>
        <Row>
          <Cell className="col-span-3 text-[14px] lg:col-span-4">Terminal value, discounted</Cell>
          <Cell id="dcf-tv" f="={dcf-f5}*(1+TG)/(WACC-TG)*{dcf-d5}" className="col-span-1 text-right font-mono text-[14px] lg:col-span-2">
            {num(terminalPv)}
          </Cell>
        </Row>
        <Row>
          <Cell className="col-span-3 text-[14px] font-semibold lg:col-span-4">Enterprise value</Cell>
          <Cell
            id="dcf-ev"
            f="={dcf-sum}+{dcf-tv}"
            className="double col-span-1 text-right font-mono text-[15px] font-medium lg:col-span-2"
          >
            <output aria-live="off">{num(ev)}</output>
          </Cell>
        </Row>
        <Row className="mt-6">
          <Cell className="col-span-3 text-[14px] lg:col-span-4">Share from terminal value</Cell>
          <Cell f="={dcf-tv}/{dcf-ev}" className="relative col-span-1 text-right font-mono text-[14px] lg:col-span-2">
            <span aria-hidden className={`${bar} w-[calc(100%-8px)] bg-accent-soft`} style={{ transform: `scaleX(${tvShare})` }} />
            <span className="relative">{Math.round(tvShare * 100)}%</span>
          </Cell>
        </Row>
      </div>
    </div>
  );
}
