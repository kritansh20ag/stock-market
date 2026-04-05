import type { Metadata } from "next";
import "./globals.css";
import { Header } from "@/components/layout/Header";

export const metadata: Metadata = {
  title: "Trading Companion — AI-Powered Stock Analysis",
  description:
    "Multi-agent AI analysis for Indian equities. Powered by a team of AI analysts that debate to find the best trades.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen">
        <div className="relative min-h-screen">
          {/* Ambient background glow */}
          <div className="fixed inset-0 pointer-events-none">
            <div className="absolute top-0 left-1/4 w-[600px] h-[600px] bg-tc-accent/[0.03] rounded-full blur-[120px]" />
            <div className="absolute bottom-0 right-1/4 w-[500px] h-[500px] bg-tc-bull/[0.02] rounded-full blur-[100px]" />
          </div>

          <Header />
          <main className="relative z-10">{children}</main>
        </div>
      </body>
    </html>
  );
}
