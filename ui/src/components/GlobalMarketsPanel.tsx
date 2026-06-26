import type { GlobalMarket } from "../types";
import { formatNumber, formatPct } from "../utils/display";

type Props = {
  markets: GlobalMarket[];
};

export function GlobalMarketsPanel({ markets }: Props) {
  return (
    <section className="card">
      <div className="card-title-row">
        <h3>Global & macro cues</h3>
        <span className="chip">Overnight drivers</span>
      </div>
      <div className="market-grid">
        {markets.map((m) => {
          const positive = (m.change_pct ?? 0) >= 0;
          return (
            <article key={m.symbol} className="market-tile">
              <span className="market-label">{m.label}</span>
              <span className="market-price mono">
                {m.last !== null ? formatNumber(m.last, 2) : "—"}
              </span>
              <span className={`market-change mono ${positive ? "up" : "down"}`}>
                {formatPct(m.change_pct)}
              </span>
            </article>
          );
        })}
      </div>
    </section>
  );
}
