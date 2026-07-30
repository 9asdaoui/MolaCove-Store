import type { Metadata } from "next";
import { Cormorant_Garamond, Jost, Parisienne } from "next/font/google";
import Footer from "@/components/Footer";
import Header from "@/components/Header";
import { getStoreSettings } from "@/lib/api";
import "./globals.css";

const parisienne = Parisienne({ subsets: ["latin"], weight: "400", variable: "--font-display" });
const cormorant = Cormorant_Garamond({ subsets: ["latin"], weight: ["500", "600"], variable: "--font-heading" });
const jost = Jost({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--font-body" });

export const metadata: Metadata = {
  title: "Mola Cove",
  description: "Boutique modeste — catalogues, nouveautés et prise de contact WhatsApp",
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const storeSettings = await getStoreSettings({ next: { revalidate: 60 } } as RequestInit);

  return (
    <html lang="fr">
      <body className={`${parisienne.variable} ${cormorant.variable} ${jost.variable}`}>
        <div className="site-shell">
          <Header storeSettings={storeSettings} />
          <main className="page-shell">{children}</main>
          <Footer storeSettings={storeSettings} />
        </div>
      </body>
    </html>
  );
}
