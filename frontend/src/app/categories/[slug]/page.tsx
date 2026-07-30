import { notFound } from "next/navigation";
import CategoryAvatarNav from "@/components/CategoryAvatarNav";
import ProductGrid from "@/components/ProductGrid";
import { getCatalogCategories, getCategoryBySlug, getProducts, getStoreSettings } from "@/lib/api";

interface CategoryPageProps {
  params: Promise<{ slug: string }>;
}

export default async function CategoryPage({ params }: CategoryPageProps) {
  const { slug } = await params;

  const [category, categories, products, storeSettings] = await Promise.all([
    getCategoryBySlug(slug, { next: { revalidate: 60 } } as RequestInit),
    getCatalogCategories({ next: { revalidate: 60 } } as RequestInit),
    getProducts({ categorySlug: slug, limit: 12, sort: "display_order" }, { next: { revalidate: 60 } } as RequestInit),
    getStoreSettings({ next: { revalidate: 60 } } as RequestInit),
  ]);

  if (!category) {
    notFound();
  }

  return (
    <>
      <section className="page-section">
        <h1 className="page-title">{category.name}</h1>
        {category.description ? <p className="page-description">{category.description}</p> : null}
      </section>

      <section className="page-section">
        <CategoryAvatarNav categories={categories} activeSlug={category.slug} />
      </section>

      <section className="page-section">
        <ProductGrid products={products} storeSettings={storeSettings} />
      </section>
    </>
  );
}
