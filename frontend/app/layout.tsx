import type { Metadata } from "next";

import "./globals.css";
import { Providers } from "@/components/providers";

export const metadata: Metadata = {
  title: "InsureAI — Insurance Customer Support",
  description: "AI-powered policy Q&A and grounded claims support platform.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="font-sans antialiased bg-white text-[#111827]">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
