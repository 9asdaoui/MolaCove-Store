import Link from "next/link";
import type { StoreSettingsRead } from "@/types/catalog";

interface FooterProps {
  storeSettings?: StoreSettingsRead | null;
}

export default function Footer({ storeSettings }: FooterProps) {
  const instagramUrl = storeSettings?.instagram_url ??
    (storeSettings?.instagram_handle ? `https://www.instagram.com/${storeSettings.instagram_handle.replace(/^@/, "")}` : "#");

  return (
    <footer className="site-footer">
      <div className="site-footer__block">
        <p className="site-footer__label">WhatsApp</p>
        <a href={`https://wa.me/${(storeSettings?.whatsapp_number ?? "").replace(/[^\d+]/g, "")}`} className="link-inline">
          {storeSettings?.whatsapp_number ?? "À venir"}
        </a>
      </div>
      <div className="site-footer__block">
        <p className="site-footer__label">Instagram</p>
        <a href={instagramUrl} target="_blank" rel="noreferrer" className="link-inline">
          {storeSettings?.instagram_handle ?? "@molacove"}
        </a>
      </div>
      <div className="site-footer__block">
        <p className="site-footer__label">Adresse</p>
        <p>{storeSettings?.address_text ?? "Salé, Maroc"}</p>
        {storeSettings?.google_maps_url ? (
          <Link href={storeSettings.google_maps_url} className="link-inline">
            Voir sur Google Maps
          </Link>
        ) : null}
      </div>
      <div className="site-footer__block">
        <p className="site-footer__label">Livraison</p>
        <p>{storeSettings?.delivery_policy_text ?? "Livraison sur mesure, à confirmer sur WhatsApp."}</p>
      </div>
    </footer>
  );
}
