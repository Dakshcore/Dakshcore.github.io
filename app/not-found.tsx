import type { Metadata } from "next";
import { Workbook } from "@/components/Workbook";
import { RefCell } from "@/components/RefCell";
import { Cell, LinkCell, Sheet } from "@/components/sheet";

export const metadata: Metadata = { title: "#REF! | Daksh Chaudhary" };

export default function NotFound() {
  return (
    <>
      <Workbook sheets={[{ id: "ref", name: "#REF!" }]} />
      <main id="main">
        <Sheet id="ref" name="#REF!">
          <RefCell />
          <Cell className="col-span-full mt-6 text-[15px] lg:col-span-6">
            This cell points to a page that doesn&apos;t exist.
          </Cell>
          <LinkCell href="/" icon="back" primary className="col-span-4 mt-6 lg:col-span-3">
            Back to the Summary sheet
          </LinkCell>
        </Sheet>
      </main>
    </>
  );
}
