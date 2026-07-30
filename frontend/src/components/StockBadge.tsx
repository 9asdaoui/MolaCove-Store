interface StockBadgeProps {
  status: string;
}

export default function StockBadge({ status }: StockBadgeProps) {
  switch (status) {
    case "low_stock":
      return <span className="stock-badge stock-low">Il en reste peu</span>;
    case "out_of_stock":
      return <span className="stock-badge stock-out">Épuisé</span>;
    default:
      return null;
  }
}
