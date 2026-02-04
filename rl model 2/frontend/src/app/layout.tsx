import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Ω-GELIN | Universal Ethical Logistics Intelligence Platform",
  description: "Optimizing global logistics with ethical intelligence.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
      </head>
      <body>
        <div className="dashboard-container">
          <header>
            <h1 className="title-gradient">Ω-GELIN</h1>
          </header>
          {children}
        </div>
      </body>
    </html>
  );
}
