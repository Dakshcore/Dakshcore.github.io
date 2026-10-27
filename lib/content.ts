/*
  Single source of truth for page content.

  Every value set to `null` is a [FILL] slot. The page renders a visible
  dashed "[FILL]" marker for it until you replace `null` with the real value.
  Image paths are relative to /public (e.g. "/media/portrait.jpg").
*/

export const site = {
  name: "Daksh Chaudhary",
  url: "https://dakshcore.github.io",
  email: "dakshchaudhary.official@outlook.com",
  linkedin: "https://www.linkedin.com/in/dakshchaudhary-finance",
  github: "https://github.com/Dakshcore",
  // Exported from Daksh_Chaudhary_Resume_Finance_v9.docx. Replace the file to update it.
  resume: "/resume.pdf" as string | null,
};

export const about = {
  degree: "B.Sc. (Hons.) Computer Science",
  college: "Keshav Mahavidyalaya, University of Delhi",
  year: "Second year, graduating 2029 (expected)",
  base: "Delhi NCR",
  seeking: "Equity research, PMS and hedge funds, VC/PE",
  // [FILL] Portrait photo, 4:5, at least 1200x1500. Save as public/media/portrait.jpg.
  portrait: null as string | null,
};

export type Metric = { label: string; value: string | null; note?: string };

export const titan = {
  company: "Titan Company",
  ticker: "NSE: TITAN",
  // Dates and figures below are from the resume (v9).
  dates: "September to October 2026",
  tool: "Excel and Python",
  repo: "https://github.com/Dakshcore/titan-valuation",
  // [FILL] Put the workbook at public/files/titan-dcf.xlsx, then set this to "/files/titan-dcf.xlsx".
  modelFile: null as string | null,
  // [FILL] Screenshot of the model's output sheet, 16:10, at least 1600x1000. public/media/titan-dcf.png
  screenshot: null as string | null,
  metrics: [
    { label: "FCFF DCF, per share", value: "₹2,131" },
    { label: "Discounted earnings, per share", value: "₹4,058" },
    { label: "NSE close, 1 Oct 2026", value: "₹4,515.70" },
    { label: "EBIT margin the price needs", value: "14.6%", note: "vs a 9.5% average" },
  ] as Metric[],
  // The same figures as numbers, for the charts. Keep in step with `metrics`.
  perShare: [
    { label: "FCFF DCF", value: 2131, kind: "model" },
    { label: "Discounted earnings", value: 4058, kind: "model" },
    { label: "NSE close, 1 Oct 2026", value: 4515.7, kind: "price" },
  ],
  margin: { average: 9.5, needed: 14.6 },
};

// Matches the Tools line on the resume, plus React (Iron Path) and GitHub.
export const toolkit = ["Excel", "Python", "pandas", "NumPy", "SciPy", "Claude API", "React", "Git", "GitHub"];

export type Research = {
  name: string;
  kind: string;
  date: string;
  stack: string;
  repo: string;
  figure: { value: string; label: string };
  points: string[];
};

// From the resume (v9), in the resume's order. Titan has its own section.
export const research: Research[] = [
  {
    name: "Senco Gold (NSE: SENCO)",
    kind: "Initiating coverage report",
    date: "Oct 2026",
    stack: "Python, pandas, NumPy, SciPy, Matplotlib",
    repo: "https://github.com/Dakshcore/senco-initiation",
    figure: { value: "Buy, ₹449", label: "Target, +41% vs ₹317.4 on 1 Oct 2026" },
    points: [
      "A 10-page report built on a Python model of FY21 to FY26 Screener.in financials and a scorecard of 186 guidance statements from 13 earnings calls (39 of 60 scorable met or beaten).",
      "Target set on peer multiples, as FY27 to FY31 free cash flow is negative in all three cases. A reverse DCF shows the price implies a 7.64% EBITDA margin, inside the 7.5 to 7.8% guide.",
    ],
  },
  {
    name: "Valuation Report Copilot",
    kind: "IBBI-format IBC valuation reports",
    date: "Oct 2026",
    stack: "Python, openpyxl, python-docx, Claude API",
    repo: "https://github.com/Dakshcore/valuer-copilot",
    figure: { value: "52", label: "Unit tests" },
    points: [
      "Builds IBC valuation reports in the IBBI/RV/103/2026 format from one Excel workbook: FCFF DCF, comps, receivables recovery, fair and liquidation values.",
      "LLM drafting of narrative sections at about $0.02 per report, with a check that flags any figure not in the supplied inputs.",
    ],
  },
  {
    name: "Options Pricer",
    kind: "Black-Scholes, binomial trees and Monte Carlo",
    date: "Sep 2026",
    stack: "Python, NumPy, SciPy, pandas",
    repo: "https://github.com/Dakshcore/options-pricer",
    figure: { value: "101", label: "NIFTY options, implied volatility from NSE data" },
    points: [
      "A pricing library (Black-Scholes with Greeks, CRR binomial trees, Monte Carlo with antithetic variates) that reproduces Hull's examples, such as the American put at 4.283 with 500 steps.",
      "Maps the volatility skew: 11.2% at the forward vs 19.2% for strikes 10% below it.",
    ],
  },
];

export type Project = {
  name: string;
  summary: string;
  facts?: string[];
  stack?: string;
  image: string | null;
  imageHint: string;
  links: { label: string; href: string | null }[];
};

export const projects: Record<"ironPath" | "naksh" | "clipping", Project> = {
  ironPath: {
    name: "Iron Path",
    summary: "A React app for tracking calisthenics training.",
    stack: "React",
    // [FILL] App screenshot, 16:10, at least 1600x1000. public/media/iron-path.png
    image: null,
    imageHint: "Iron Path screenshot, 16:10",
    links: [
      { label: "Live app", href: null }, // [FILL] deployed URL
      { label: "Code", href: null }, // [FILL] GitHub repo URL
    ],
  },
  naksh: {
    name: "NAKSH",
    summary:
      "PR Head of Keshav Mahavidyalaya's fashion society since June 2026. I also do its design work.",
    facts: [
      "Recruited 28 members from the incoming first-year batch through campus-wide outreach.",
      "Grew the society's Instagram views 42% by planning content around society events.",
    ],
    // [FILL] One piece of your NAKSH design work, 4:3, at least 1200x900. public/media/naksh.jpg
    image: null,
    imageHint: "NAKSH design sample, 4:3",
    links: [
      { label: "Society page", href: null }, // [FILL] NAKSH page or your design portfolio, or delete this line
    ],
  },
  clipping: {
    name: "Clipping automation",
    summary: "A repository that automates a clipping workflow for Whop Content Rewards.",
    image: null,
    imageHint: "",
    links: [
      { label: "Code", href: null }, // [FILL] GitHub repo URL
    ],
  },
};
