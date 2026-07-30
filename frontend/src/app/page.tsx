import CategoryAvatarNav from "@/components/CategoryAvatarNav";
import EmptyState from "@/components/EmptyState";
import FeaturedProductFrame from "@/components/FeaturedProductFrame";
import ProductGrid from "@/components/ProductGrid";
import { getCatalogCategories, getProducts, getStoreSettings } from "@/lib/api";

export default async function HomePage() {
  const [categories, featuredProducts, products, storeSettings] = await Promise.all([
    getCatalogCategories({ next: { revalidate: 60 } } as RequestInit),
    getProducts({ isFeatured: true, limit: 1, sort: "display_order" }, { next: { revalidate: 60 } } as RequestInit),
    getProducts({ limit: 8, sort: "newest" }, { next: { revalidate: 60 } } as RequestInit),
    getStoreSettings({ next: { revalidate: 60 } } as RequestInit),
  ]);

  const featuredProduct = featuredProducts[0] ?? products[0] ?? null;

  return (
    <>
      <section className="hero-card">
        <div className="hero-card__content">
          <p className="eyebrow">Nouveautés</p>
          <h1 className="hero-card__title">{storeSettings?.store_name ?? "Mola Cove"}</h1>
          <p className="hero-card__text">
            {storeSettings?.tagline ?? "Une boutique pensée pour les pièces qui racontent votre élégance."}
          </p>
        </div>
        {categories.length ? (
          <p className="hero-card__text">Découvrez les catégories et les pièces à commander en un clic.</p>
        ) : (
          <EmptyState title="Les nouveautés arrivent bientôt ✨" description="Le catalogue se remplit doucement pour vous." />
        )}
      </section>

      <section className="page-section">
        {categories.length ? (
          <CategoryAvatarNav categories={categories} />
        ) : (
          <EmptyState title="Les nouveautés arrivent bientôt ✨" description="La boutique ouvre bientôt ses nouvelles collections." />
        )}
      </section>

      <section className="page-section">
        <FeaturedProductFrame product={featuredProduct} />
      </section>

      <section className="page-section">
        <div className="product-card__intro" style={{ marginBottom: "0.9rem" }}>
          <h2 className="section-title">La collection</h2>
          <p className="page-description">Des pièces choisies pour une visite simple, fluide et romantique.</p>
        </div>
        <ProductGrid products={products} storeSettings={storeSettings} />
      </section>
    </>
  );
}
