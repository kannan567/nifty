import type { DashboardData } from "../types";
import {
  biasColor,
  formatMoveLabel,
  formatNumber,
  formatPct,
  moveLabelColor,
} from "../utils/display";

type Props = {
  prediction: DashboardData["prediction"];
  nifty: DashboardData["nifty"];
  vix: DashboardData["vix"];
};

export function PredictionCard({ prediction, nifty, vix }: Props) {
  const color = biasColor(prediction.bias);
  const moveColor = moveLabelColor(prediction.today_move_label);

  return (
    <section className="card prediction-card" style={{ borderColor: color }}>
      <div className="prediction-header">
        <div>
          <p className="eyebrow">Today&apos;s Nifty prediction</p>
          <h2 style={{ color: moveColor }}>
            {formatMoveLabel(prediction.today_move_label)}
          </h2>
          <p className="move-pct mono" style={{ color: moveColor }}>
            {formatPct(prediction.today_move_pct)} expected move
          </p>
        </div>
        <div className="prediction-badges">
          <div className="confidence-ring" style={{ borderColor: color }}>
            <span className="confidence-value">{prediction.confidence}%</span>
            <span className="confidence-label">confidence</span>
          </div>
          <span className="bias-pill" style={{ borderColor: color, color }}>
            {prediction.bias}
          </span>
        </div>
      </div>

      <p className="prediction-summary">{prediction.summary}</p>
      <p className="action-plan">
        <strong>Plan:</strong> {prediction.action_plan}
      </p>

      <div className="signal-counts">
        <span className="count-bull">▲ {prediction.bullish_count} bullish</span>
        <span className="count-neutral">● {prediction.neutral_count} neutral</span>
        <span className="count-bear">▼ {prediction.bearish_count} bearish</span>
        <span className="count-total">of {prediction.signals.length} signals</span>
      </div>

      <div className="prediction-metrics prediction-metrics--wide">
        <div>
          <span className="metric-label">Expected close</span>
          <span className="metric-value mono">
            {formatNumber(prediction.expected_close, 2)}
          </span>
        </div>
        <div>
          <span className="metric-label">Support</span>
          <span className="metric-value mono up">
            {formatNumber(prediction.support, 0)}
          </span>
        </div>
        <div>
          <span className="metric-label">Resistance</span>
          <span className="metric-value mono down">
            {formatNumber(prediction.resistance, 0)}
          </span>
        </div>
        <div>
          <span className="metric-label">Implied gap</span>
          <span className="metric-value mono">
            {prediction.expected_gap_pts !== null
              ? `${prediction.expected_gap_pts > 0 ? "+" : ""}${prediction.expected_gap_pts} pts`
              : "—"}
          </span>
        </div>
        <div>
          <span className="metric-label">Nifty now</span>
          <span className="metric-value mono">
            {formatNumber(nifty.last, 2)}{" "}
            <small className={nifty.change_pct && nifty.change_pct >= 0 ? "up" : "down"}>
              ({formatPct(nifty.change_pct)})
            </small>
          </span>
        </div>
        <div>
          <span className="metric-label">India VIX</span>
          <span className="metric-value mono">
            {formatNumber(vix.last, 2)}{" "}
            <small className={vix.change_pct && vix.change_pct >= 0 ? "down" : "up"}>
              ({formatPct(vix.change_pct)})
            </small>
          </span>
        </div>
        <div>
          <span className="metric-label">Composite score</span>
          <span className="metric-value mono">{prediction.score.toFixed(3)}</span>
        </div>
        <div>
          <span className="metric-label">Prev range</span>
          <span className="metric-value mono">
            {formatNumber(nifty.prev_day_low, 0)} – {formatNumber(nifty.prev_day_high, 0)}
          </span>
        </div>
      </div>
    </section>
  );
}
