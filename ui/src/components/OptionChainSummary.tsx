import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { OptionStrike } from "../types";
import { formatNumber } from "../utils/display";

type Props = {
  strikes: OptionStrike[];
  pcr: number | null;
  maxCall: number | null;
  maxPut: number | null;
  maxPain: number | null;
  fiiNet: number | null;
  diiNet: number | null;
  underlying: number | null;
};

export function OptionChainSummary({
  strikes,
  pcr,
  maxCall,
  maxPut,
  maxPain,
  fiiNet,
  diiNet,
  underlying,
}: Props) {
  return (
    <section className="card">
      <div className="card-title-row">
        <h3>Options snapshot</h3>
        <span className="chip">Nifty chain OI</span>
      </div>

      <div className="oi-stats oi-stats--dense">
        <div>
          <span className="metric-label">PCR</span>
          <span className="metric-value mono">{pcr !== null ? pcr.toFixed(2) : "—"}</span>
        </div>
        <div>
          <span className="metric-label">Max Pain</span>
          <span className="metric-value mono">{formatNumber(maxPain, 0)}</span>
        </div>
        <div>
          <span className="metric-label">Max Put OI</span>
          <span className="metric-value mono">{formatNumber(maxPut, 0)}</span>
        </div>
        <div>
          <span className="metric-label">Max Call OI</span>
          <span className="metric-value mono">{formatNumber(maxCall, 0)}</span>
        </div>
        <div>
          <span className="metric-label">FII (prev)</span>
          <span className={`metric-value mono ${fiiNet && fiiNet >= 0 ? "up" : "down"}`}>
            {fiiNet !== null ? `₹${formatNumber(fiiNet, 0)} Cr` : "—"}
          </span>
        </div>
        <div>
          <span className="metric-label">DII (prev)</span>
          <span className={`metric-value mono ${diiNet && diiNet >= 0 ? "up" : "down"}`}>
            {diiNet !== null ? `₹${formatNumber(diiNet, 0)} Cr` : "—"}
          </span>
        </div>
        <div>
          <span className="metric-label">Spot</span>
          <span className="metric-value mono">{formatNumber(underlying, 2)}</span>
        </div>
      </div>

      {strikes.length === 0 ? (
        <p className="empty-state">Option chain unavailable (NSE may block automated access).</p>
      ) : (
        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={strikes}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
              <XAxis dataKey="strike" tick={{ fill: "#94a3b8", fontSize: 10 }} />
              <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} />
              <Tooltip
                contentStyle={{
                  background: "#0f172a",
                  border: "1px solid rgba(255,255,255,0.1)",
                  borderRadius: 8,
                }}
              />
              <Legend />
              <Bar dataKey="put_oi" name="Put OI" fill="#22c55e" radius={[4, 4, 0, 0]} />
              <Bar dataKey="call_oi" name="Call OI" fill="#ef4444" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}
