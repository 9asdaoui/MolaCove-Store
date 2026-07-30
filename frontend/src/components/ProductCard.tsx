import Link from "next/link";
import { buildImageUrl } from "@/lib/api";
import type { ProductListItem, StoreSettingsRead } from "@/types/catalog";
import PriceTag from "./PriceTag";
import StockBadge from "./StockBadge";
import WhatsAppButton from "./WhatsAppButton";

interface ProductCardProps {
  product: ProductListItem;
  storeSettings?: StoreSettingsRead | null;
}

export default function ProductCard({ product, storeSettings }: ProductCardProps) {
  const imageUrl = buildImageUrl(product.primary_image_thumbnail);

  return (
    <article className="product-card">
      <Link href={`/products/${product.slug}`} className="product-card__media">
        {imageUrl ? (
          <img src={imageUrl} alt={product.name} className="product-card__image" />
        ) : (
          <div className="product-card__image product-card__image--empty" aria-hidden="true" />
        )}
      </Link>
      <div className="product-card__body">
        <div className="product-card__intro">
          <h3 className="product-card__title">{product.name}</h3>
          <div className="product-card__meta">
            <PriceTag price={product.price} compareAtPrice={product.compare_at_price} />
            <StockBadge status={product.stock_status} />
          </div>
        </div>
        <WhatsAppButton
          productId={product.id}
          productName={product.name}
          price={product.price}
          storeSettings={storeSettings}
          className="product-card__cta"
        />
      </div>
    </article>
  );
}
