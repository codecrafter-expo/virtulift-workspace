import Library from "./library";
import data from "@/data/library.json";
import type { LibraryData } from "./types";

export default function Page() {
  return <Library data={data as LibraryData} />;
}
