export interface BuildWhatsAppUrlOptions {
  number: string;
  template: string;
  productName: string;
  price: string | number;
}

export function buildWhatsAppUrl({
  number,
  template,
  productName,
  price,
}: BuildWhatsAppUrlOptions): string {
  const normalizedNumber = String(number || "")
    .replace(/[^\d+]/g, "")
    .replace(/^00/, "+");

  const message = template
    .replace(/\{product_name\}/gi, productName)
    .replace(/\{price\}/gi, String(price));

  const encodedMessage = encodeURIComponent(message);

  if (!normalizedNumber) {
    return `https://wa.me/?text=${encodedMessage}`;
  }

  return `https://wa.me/${normalizedNumber}?text=${encodedMessage}`;
}
