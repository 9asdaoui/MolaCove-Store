import Link from "next/link";
import { buildImageUrl } from "@/lib/api";
import type { CategoryRead } from "@/types/catalog";

interface CategoryAvatarNavProps {
  categories: CategoryRead[];
  activeSlug?: string | null;
}

export default function CategoryAvatarNav({ categories, activeSlug }: CategoryAvatarNavProps) {
  return (
    <nav className="category-nav" aria-label="Catégories">
      {categories.map((category) => {
        const isActive = category.slug === activeSlug;
        const imageUrl = buildImageUrl(category.thumbnail_path ?? category.image_path);

        return (
          <Link
            key={category.slug}
            href={`/categories/${category.slug}`}
            className={`category-avatar ${isActive ? "active" : ""}`.trim()}
          >
            <span className="category-avatar__ring">
              {imageUrl ? (
                <img src={imageUrl} alt={category.name} className="category-avatar__image" />
              ) : (
                <span className="category-avatar__image category-avatar__image--empty" aria-hidden="true" />
              )}
            </span>
            <span className="category-avatar__label">{category.name}</span>
          </Link>
        );
      })}
    </nav>
  );
}
