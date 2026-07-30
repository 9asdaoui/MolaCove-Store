"use client";

import { useState } from "react";
import { buildImageUrl } from "@/lib/api";
import type { ProductDetail } from "@/types/catalog";

interface ProductImageGalleryProps {
  product: ProductDetail;
}

export default function ProductImageGallery({ product }: ProductImageGalleryProps) {
  const [activeIndex, setActiveIndex] = useState(0);
  const images = product.images ?? [];

  if (!images.length) {
    return null;
  }

  const currentImage = images[activeIndex];
  const imageUrl = buildImageUrl(currentImage?.medium_path);

  return (
    <div className="gallery">
      <div className="gallery__stage">
        {imageUrl ? (
          <img src={imageUrl} alt={product.name} className="gallery__image" />
        ) : (
          <div className="gallery__image gallery__image--empty" aria-hidden="true" />
        )}
      </div>
      {images.length > 1 ? (
        <div className="gallery__actions">
          <button
            type="button"
            className="icon-button"
            onClick={() => setActiveIndex((prev) => (prev > 0 ? prev - 1 : images.length - 1))}
          >
            ←
          </button>
          <div className="gallery__dots">
            {images.map((_, index) => (
              <button
                key={`${product.slug}-${index}`}
                type="button"
                className={`gallery__dot ${index === activeIndex ? "active" : ""}`.trim()}
                onClick={() => setActiveIndex(index)}
                aria-label={`Voir la photo ${index + 1}`}
              />
            ))}
          </div>
          <button
            type="button"
            className="icon-button"
            onClick={() => setActiveIndex((prev) => (prev < images.length - 1 ? prev + 1 : 0))}
          >
            →
          </button>
        </div>
      ) : null}
    </div>
  );
}
