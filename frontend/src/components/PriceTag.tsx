import type { Money } from "@/types/catalog";

interface PriceTagProps {
  price: Money;
  compareAtPrice?: Money | null;
}

function toNumber(value: Money): number {
  const n = typeof value === "number" ? value : Number(value);
  return Number.isFinite(n) ? n : 0;
}

function formatPrice(value: Money) {
  return `${new Intl.NumberFormat("fr-MA", {
    maximumFractionDigits: 0,
  }).format(toNumber(value))} DH`;
}

export default function PriceTag({ price, compareAtPrice }: PriceTagProps) {
  const priceNum = toNumber(price);
  const compareNum = compareAtPrice != null ? toNumber(compareAtPrice) : null;

  return (
    <div className="price-tag" aria-label={`Prix ${formatPrice(price)}`}>
      <span className="price-current">{formatPrice(price)}</span>
      {compareNum != null && compareNum > priceNum ? (
        <span className="price-compare">{formatPrice(compareAtPrice!)}</span>
      ) : null}
    </div>
  );
}
