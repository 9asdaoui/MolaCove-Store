import Link from "next/link";
import type { StoreSettingsRead } from "@/types/catalog";

interface FooterProps {
  storeSettings?: StoreSettingsRead | null;
}

export default function Footer({ storeSettings }: FooterProps) {
  const whatsappNumber = storeSettings?.whatsapp_number?.trim() || null;
  const instagramHandle = storeSettings?.instagram_handle?.trim() || null;
  const instagramUrl =
    storeSettings?.instagram_url ??
    (instagramHandle
      ? `https://www.instagram.com/${instagramHandle.replace(/^@/, "")}`
      : null);
  const addressText = storeSettings?.address_text?.trim() || null;
  const googleMapsUrl = storeSettings?.google_maps_url?.trim() || null;
  const deliveryPolicy = storeSettings?.delivery_policy_text?.trim() || null;

  const hasAny =
    whatsappNumber || instagramUrl || addressText || googleMapsUrl || deliveryPolicy;

  if (!hasAny) {
    return null;
  }

  return (
    <footer className="site-footer">
      {whatsappNumber ? (
        <div className="site-footer__block">
          <p className="site-footer__label">WhatsApp</p>
          <a
            href={`https://wa.me/${whatsappNumber.replace(/\D/g, "")}`}
            className="link-inline"
            target="_blank"
            rel="noreferrer"
          >
            {whatsappNumber}
          </a>
        </div>
      ) : null}

      {instagramUrl ? (
        <div className="site-footer__block">
          <p className="site-footer__label">Instagram</p>
          <a href={instagramUrl} target="_blank" rel="noreferrer" className="link-inline">
            {instagramHandle ?? "Instagram"}
          </a>
        </div>
      ) : null}

      {addressText || googleMapsUrl ? (
        <div className="site-footer__block">
          <p className="site-footer__label">Adresse</p>
          {addressText ? <p>{addressText}</p> : null}
          {googleMapsUrl ? (
            <Link href={googleMapsUrl} className="link-inline" target="_blank" rel="noreferrer">
              Voir sur Google Maps
            </Link>
          ) : null}
        </div>
      ) : null}

      {deliveryPolicy ? (
        <div className="site-footer__block">
          <p className="site-footer__label">Livraison</p>
          <p>{deliveryPolicy}</p>
        </div>
      ) : null}
    </footer>
  );
}
