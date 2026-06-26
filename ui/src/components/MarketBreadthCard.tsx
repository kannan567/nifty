import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import type { MarketBreadth } from "../types";
import { formatNumber } from "../utils/display";

const SLICES = [
  { key: "advances" as const, label: "Advances", color: "#22c55e" },
  { key: "declines" as const, label: "Declines", color: "#ef4444" },
  { key: "unchanged" as const, label: "Unchanged", color: "#f59e0b" },
];

type Props = {
  breadth: MarketBreadth;
};

export function MarketBreadthCard({ breadth }: Props) {
  const pieData = SLICES.map((s) => ({
    name: s.label,
    value: breadth[s.key] ?? 0,
    fill: s.color,
  })).filter((d) => d.value > 0);

  const hasData = pieData.length > 0;

  return (
    <section className="card market-breadth-card">
      <div className="card-title-row">
        <div>
          <h3>Market breadth</h3>
          <p className="subtitle">
            Stock traded {formatNumber(breadth.stocks_traded, 0)} · advances, declines and
            unchanged
          </p>
        </div>
      </div>

      {!hasData ? (
        <p className="empty-state">
          Breadth data unavailable — market may be closed or NSE request blocked.
        </p>
      ) : (
        <div className="chart-wrap chart-wrap--compact">
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie
                data={pieData}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={100}
                paddingAngle={2}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
              >
                {pieData.map((entry) => (
                  <Cell key={entry.name} fill={entry.fill} />
                ))}
              </Pie>
              <Tooltip formatter={(value: number) => value.toLocaleString("en-IN")} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}
