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
import type { CountryFlowsData } from "../types";
import { formatNumber } from "../utils/display";

type Props = {
  flows: CountryFlowsData;
};

export function CountryFlowChart({ flows }: Props) {
  const chartData = flows.countries.map((c) => ({
    country: c.country.length > 14 ? `${c.country.slice(0, 12)}…` : c.country,
    fullCountry: c.country,
    invest_cr: c.invest_cr,
    exit_cr: c.exit_cr,
    net_cr: c.net_cr,
  }));

  const methodLabel =
    flows.method === "nse_gross_nsdl_weights"
      ? "NSE + NSDL countries"
      : flows.method === "nsdl_country_net"
        ? "NSDL country report"
        : flows.method === "nse_gross_allocated"
          ? "NSE FII + country weights"
          : "Unavailable";

  return (
    <section className="card country-flow-card">
      <div className="card-title-row">
        <div>
          <h3>Country-wise FPI flow</h3>
          <p className="subtitle">
            Foreign investors entering vs exiting Indian markets
            {flows.date ? ` · ${flows.date}` : ""}
          </p>
        </div>
        <span className="chip">{methodLabel}</span>
      </div>

      <div className="flow-summary">
        <div className="flow-pill invest">
          <span className="flow-pill-label">Investment (Buy)</span>
          <span className="flow-pill-value mono">
            ₹{formatNumber(flows.total_buy_cr, 0)} Cr
          </span>
        </div>
        <div className="flow-arrow" aria-hidden="true">
          ⇄
        </div>
        <div className="flow-pill exit">
          <span className="flow-pill-label">Exit (Sell)</span>
          <span className="flow-pill-value mono">
            ₹{formatNumber(flows.total_sell_cr, 0)} Cr
          </span>
        </div>
        <div className="flow-pill net">
          <span className="flow-pill-label">Net flow</span>
          <span
            className={`flow-pill-value mono ${
              (flows.total_net_cr ?? 0) >= 0 ? "up" : "down"
            }`}
          >
            ₹{formatNumber(flows.total_net_cr, 0)} Cr
          </span>
        </div>
      </div>

      {chartData.length === 0 ? (
        <p className="empty-state">{flows.note}</p>
      ) : (
        <>
          <div className="chart-wrap chart-wrap--tall">
            <ResponsiveContainer width="100%" height={360}>
              <BarChart data={chartData} layout="vertical" margin={{ left: 8, right: 16 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                <XAxis
                  type="number"
                  tick={{ fill: "#94a3b8", fontSize: 11 }}
                  tickFormatter={(v) => `₹${v}`}
                />
                <YAxis
                  type="category"
                  dataKey="country"
                  width={100}
                  tick={{ fill: "#94a3b8", fontSize: 11 }}
                />
                <Tooltip
                  contentStyle={{
                    background: "#0f172a",
                    border: "1px solid rgba(255,255,255,0.1)",
                    borderRadius: 8,
                  }}
                  formatter={(value: number, name: string) => [
                    `₹${value.toLocaleString("en-IN")} Cr`,
                    name === "invest_cr" ? "Investment" : "Exit",
                  ]}
                />
                <Legend
                  formatter={(value) =>
                    value === "invest_cr" ? "Investment (enter)" : "Exit (close)"
                  }
                />
                <Bar
                  dataKey="invest_cr"
                  name="invest_cr"
                  fill="#22c55e"
                  radius={[0, 4, 4, 0]}
                />
                <Bar dataKey="exit_cr" name="exit_cr" fill="#ef4444" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="flow-note">{flows.note}</p>
        </>
      )}
    </section>
  );
}
