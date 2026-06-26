import type { Signal } from "../types";
import { scoreBarWidth } from "../utils/display";

type Props = {
  signals: Signal[];
};

export function SignalGrid({ signals }: Props) {
  const categories = [...new Set(signals.map((s) => s.category))];

  return (
    <section className="card">
      <div className="card-title-row">
        <h3>Signal breakdown</h3>
        <span className="chip">Weighted scoring</span>
      </div>

      {categories.map((category) => (
        <div key={category} className="signal-category">
          <h4>{category}</h4>
          <div className="signal-list">
            {signals
              .filter((s) => s.category === category)
              .map((signal) => (
                <article key={signal.name} className="signal-item">
                  <div className="signal-top">
                    <strong>{signal.name}</strong>
                    <span className="mono signal-value">{signal.value}</span>
                  </div>
                  <p className="signal-detail">{signal.detail}</p>
                  <div className="score-bar-track">
                    <div
                      className={`score-bar-fill ${signal.score >= 0 ? "bull" : "bear"}`}
                      style={{ width: scoreBarWidth(signal.score) }}
                    />
                  </div>
                  <div className="signal-meta">
                    <span>Score {signal.score.toFixed(2)}</span>
                    <span>Weight ×{signal.weight}</span>
                  </div>
                </article>
              ))}
          </div>
        </div>
      ))}
    </section>
  );
}
