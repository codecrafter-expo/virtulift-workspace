import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Celeste · Creative review library",
  description: "Original ads, source copy and observed runtime beside Celeste L’Amour recreations.",
  robots: { index: false, follow: false },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
