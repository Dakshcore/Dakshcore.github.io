import { Workbook } from "@/components/Workbook";
import { Summary } from "@/components/sheets/Summary";
import { Titan } from "@/components/sheets/Titan";
import { Coverage } from "@/components/sheets/Coverage";
import { Work } from "@/components/sheets/Work";
import { AboutSheet } from "@/components/sheets/AboutSheet";
import { ContactSheet } from "@/components/sheets/ContactSheet";

const sheets = [
  { id: "summary", name: "Summary" },
  { id: "titan", name: "Titan" },
  { id: "coverage", name: "Coverage" },
  { id: "work", name: "Work" },
  { id: "about", name: "About" },
  { id: "contact", name: "Contact" },
];

export default function Home() {
  return (
    <>
      <Workbook sheets={sheets} />
      <main id="main">
        <Summary />
        <Titan />
        <Coverage />
        <Work />
        <AboutSheet />
        <ContactSheet />
      </main>
    </>
  );
}
