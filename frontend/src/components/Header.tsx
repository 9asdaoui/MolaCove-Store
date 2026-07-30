import Link from "next/link";
import type { StoreSettingsRead } from "@/types/catalog";

interface HeaderProps {
  storeSettings?: StoreSettingsRead | null;
}

export default function Header({ storeSettings }: HeaderProps) {
  const name = storeSettings?.store_name || "Mola Cove";

  return (
    <header className="site-header">
      <Link href="/" className="site-brand font-display">
        <span>{name}</span>
      </Link>
      <div className="site-header__meta">
        <span className="eyebrow">Boutique privée</span>
      </div>
    </header>
  );
}
