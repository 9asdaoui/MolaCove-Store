import Link from "next/link";
import { buildImageUrl } from "@/lib/api";
import type { ProductListItem } from "@/types/catalog";
import EmptyState from "./EmptyState";

interface FeaturedProductFrameProps {
  product: ProductListItem | null;
}

export default function FeaturedProductFrame({ product }: FeaturedProductFrameProps) {
  if (!product) {
    return (
      <div className="feature-frame">
        <EmptyState title="Les nouveautés arrivent bientôt ✨" description="Revenez vite pour découvrir la prochaine collection." />
      </div>
    );
  }

  return (
    <div className="feature-frame">
      <div className="feature-frame__ring">
        <Link href={`/products/${product.slug}`} className="feature-frame__media">
          <img
            src={buildImageUrl(product.primary_image_thumbnail)}
            alt={product.name}
            className="feature-frame__image"
          />
        </Link>
      </div>
      <div className="feature-frame__copy">
        <p className="eyebrow">Nouveauté</p>
        <h2 className="section-title">{product.name}</h2>
      </div>
    </div>
  );
}
