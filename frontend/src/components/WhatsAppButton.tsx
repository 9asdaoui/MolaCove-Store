"use client";

import { postProductInquiry } from "@/lib/api";
import { buildWhatsAppUrl } from "@/lib/whatsapp";
import type { Money, StoreSettingsRead } from "@/types/catalog";

interface WhatsAppButtonProps {
  productId: number;
  productName: string;
  price: Money;
  storeSettings?: StoreSettingsRead | null;
  className?: string;
}

export default function WhatsAppButton({
  productId,
  productName,
  price,
  storeSettings,
  className,
}: WhatsAppButtonProps) {
  const handleClick = () => {
    const number = storeSettings?.whatsapp_number ?? "";
    const template =
      storeSettings?.whatsapp_message_template ??
      "Bonjour Mola Cove 🌙 Je suis intéressé(e) par : {product_name} – {price} DH. Merci !";

    const url = buildWhatsAppUrl({
      number,
      template,
      productName,
      price,
    });

    // Fire-and-forget — do not block the WhatsApp redirect
    void postProductInquiry(productId).catch(() => undefined);

    if (typeof window !== "undefined") {
      window.open(url, "_blank", "noopener,noreferrer");
    }
  };

  return (
    <button type="button" className={`cta-button ${className ?? ""}`.trim()} onClick={handleClick}>
      <span className="wa-icon" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none">
          <path
            d="M20.1 3.9A11.3 11.3 0 0 0 4.7 19.2L3 21l1.8-1.5a11.3 11.3 0 0 0 5.3 1.3h.1A11.3 11.3 0 0 0 20.1 3.9Zm-2.6 10.2c-.1.2-.4.4-.8.5-.2 0-.4 0-.6-.1-.7-.2-1.5-.5-2.2-.9a8.6 8.6 0 0 1-2.1-1.7 4.7 4.7 0 0 1-.8-1.2c-.1-.2 0-.4.1-.6l.3-.4c.1-.1.2-.2.3-.2h.2c.1 0 .2 0 .3.2l.4.8c.1.2.2.4.1.6a6 6 0 0 0-.2.6 3.3 3.3 0 0 0 .2.7c.1.2.4.4.6.5a5.3 5.3 0 0 0 1.2.6c.2.1.4.1.6 0l.6-.6c.1-.1.2-.2.3-.2h.3c.1 0 .2.1.2.2l.3.6c.1.2 0 .4-.1.6Z"
            fill="#25D366"
          />
        </svg>
      </span>
      Commander sur WhatsApp
    </button>
  );
}
