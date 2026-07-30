import { notFound } from "next/navigation";
import PriceTag from "@/components/PriceTag";
import ProductImageGallery from "@/components/ProductImageGallery";
import StockBadge from "@/components/StockBadge";
import WhatsAppButton from "@/components/WhatsAppButton";
import { getProductBySlug, getStoreSettings } from "@/lib/api";
import type { ProductAttributeRead } from "@/types/catalog";

interface ProductPageProps {
  params: Promise<{ slug: string }>;
}

export default async function ProductPage({ params }: ProductPageProps) {
  const { slug } = await params;

  const [product, storeSettings] = await Promise.all([
    getProductBySlug(slug, { next: { revalidate: 60 } } as RequestInit),
    getStoreSettings({ next: { revalidate: 60 } } as RequestInit),
  ]);

  if (!product) {
    notFound();
  }

  return (
    <div className="details-layout">
      <section className="details-card">
        <ProductImageGallery product={product} />
      </section>

      <section className="details-card">
        <p className="eyebrow">{product.category?.name ?? "Collection"}</p>
        <h1 className="page-title">{product.name}</h1>
        {product.description ? <p className="page-description">{product.description}</p> : null}
        <div className="product-card__meta">
          <PriceTag price={product.price} compareAtPrice={product.compare_at_price} />
          <StockBadge status={product.stock_status} />
        </div>

        {product.attributes.length ? (
          <div>
            <p className="eyebrow">Détails</p>
            <div className="attribute-list">
              {product.attributes.map((attribute: ProductAttributeRead) => (
                <div key={attribute.id} className="attribute-item">
                  <span className="attribute-label">{attribute.label}</span>
                  <span>{attribute.value}</span>
                </div>
              ))}
            </div>
          </div>
        ) : null}

        {product.sizes.length ? (
          <div>
            <p className="eyebrow">Tailles</p>
            <div className="pill-row">
              {product.sizes.map((size) => (
                <span key={size.id} className="pill">{size.label}</span>
              ))}
            </div>
          </div>
        ) : null}

        {product.colors.length ? (
          <div>
            <p className="eyebrow">Couleurs</p>
            <div className="pill-row">
              {product.colors.map((color) => (
                <span key={color.id} className="pill">{color.name}</span>
              ))}
            </div>
          </div>
        ) : null}

        {product.tags.length ? (
          <div>
            <p className="eyebrow">Émotions</p>
            <div className="pill-row">
              {product.tags.map((tag) => (
                <span key={tag.id} className="pill">{tag.name}</span>
              ))}
            </div>
          </div>
        ) : null}

        <WhatsAppButton
          productId={product.id}
          productName={product.name}
          price={product.price}
          storeSettings={storeSettings}
        />
      </section>
    </div>
  );
}
