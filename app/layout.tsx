import type { Metadata, Viewport } from "next";
import { Archivo, JetBrains_Mono } from "next/font/google";
import { Motion } from "@/components/Motion";
import "./globals.css";

// Variable width axis: expanded for display, normal for reading. latin-ext carries the rupee sign.
const sans = Archivo({
  variable: "--font-archivo",
  subsets: ["latin", "latin-ext"],
  axes: ["wdth"],
});

const mono = JetBrains_Mono({
  variable: "--font-jetbrains",
  weight: ["400", "500"],
  subsets: ["latin", "latin-ext"],
  // Figures only, never the largest paint, so it should not compete with the display face for bandwidth.
  preload: false,
});

const description =
  "Second-year Computer Science student at the University of Delhi. Equity valuation in Excel and Python, apps in React. Seeking equity research, fund and VC/PE internships.";

export const metadata: Metadata = {
  metadataBase: new URL("https://dakshcore.github.io"),
  title: "Daksh Chaudhary | Finance and Computer Science",
  description,
  openGraph: {
    title: "Daksh Chaudhary",
    description,
    url: "/",
    type: "website",
  },
};

export const viewport: Viewport = {
  themeColor: "#f3f2f1",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${sans.variable} ${mono.variable} antialiased`}>
      <body className="min-h-[100dvh]">
        <a
          href="#main"
          className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:bg-accent focus:px-4 focus:py-2 focus:text-accent-ink"
          style={{ zIndex: "var(--z-skip)" }}
        >
          Skip to content
        </a>
        {children}
        <Motion />
      </body>
    </html>
  );
}
