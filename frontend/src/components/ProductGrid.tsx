import type { ProductListItem, StoreSettingsRead } from "@/types/catalog";
import EmptyState from "./EmptyState";
import ProductCard from "./ProductCard";

interface ProductGridProps {
  products: ProductListItem[];
  storeSettings?: StoreSettingsRead | null;
}

export default function ProductGrid({ products, storeSettings }: ProductGridProps) {
  if (!products.length) {
    return (
      <div className="product-grid-empty">
        <EmptyState title="Les nouveautés arrivent bientôt ✨" description="La collection se remplit doucement pour vous." />
      </div>
    );
  }

  return (
    <div className="product-grid">
      {products.map((product) => (
        <ProductCard key={product.id} product={product} storeSettings={storeSettings} />
      ))}
    </div>
  );
}
