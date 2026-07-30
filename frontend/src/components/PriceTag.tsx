import type { ProductListItem } from "@/types/catalog";

interface PriceTagProps {
  price: ProductListItem["price"];
  compareAtPrice?: ProductListItem["compare_at_price"];
}

function formatPrice(value: number) {
  return `${new Intl.NumberFormat("fr-MA", {
    maximumFractionDigits: 0,
  }).format(value)} DH`;
}

export default function PriceTag({ price, compareAtPrice }: PriceTagProps) {
  return (
    <div className="price-tag" aria-label={`Prix ${formatPrice(price)}`}>
      <span className="price-current">{formatPrice(price)}</span>
      {compareAtPrice && compareAtPrice > price ? (
        <span className="price-compare">{formatPrice(compareAtPrice)}</span>
      ) : null}
    </div>
  );
}
