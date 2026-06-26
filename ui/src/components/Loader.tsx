type LoaderProps = {
  message?: string;
  fullPage?: boolean;
  overlay?: boolean;
};

export function Loader({
  message = "Loading market signals…",
  fullPage = false,
  overlay = false,
}: LoaderProps) {
  const className = [
    "loader",
    fullPage ? "loader--full-page" : "",
    overlay ? "loader--overlay" : "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className={className} role="status" aria-live="polite" aria-busy="true">
      <div className="loader-spinner" aria-hidden="true" />
      <p className="loader-message">{message}</p>
      <p className="loader-hint">Fetching Nifty, VIX, globals & options data</p>
    </div>
  );
}
