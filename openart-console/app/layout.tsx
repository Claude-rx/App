import type { Metadata, Viewport } from "next";
import Shell from "@/components/Shell";
import { CONSOLE_ORIGIN } from "@/lib/catalog";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(CONSOLE_ORIGIN),
  title: { default: "OpenART Console", template: "%s · OpenART Console" },
  description:
    "Explore OpenART's 10,150 agent red-teaming tasks, 63,697 tools and the DTAP corpus, build evaluation runs, and drive a self-hosted OpenART runner.",
  icons: { icon: "/favicon.svg" },
  openGraph: {
    title: "OpenART Console",
    description: "Web console for OpenART — Open Agent Red Teaming in long-horizon, evolving environments.",
    url: CONSOLE_ORIGIN,
    siteName: "OpenART Console",
    type: "website",
  },
  robots: { index: true, follow: true },
};

export const viewport: Viewport = { themeColor: "#0a0c10", width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
