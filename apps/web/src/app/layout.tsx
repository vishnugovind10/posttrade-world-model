import type { Metadata } from "next";
import "./style.css";
export const metadata: Metadata = { title: "PostTrade World Model", description: "Synthetic multi-agent T+1 settlement simulation research workbench" };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
