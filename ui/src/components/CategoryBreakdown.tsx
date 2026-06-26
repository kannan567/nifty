import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { CategoryScore } from "../types";
import { categoryScoreColor } from "../utils/display";

type Props = {
  categories: CategoryScore[];
};

export function CategoryBreakdown({ categories }: Props) {
  const data = categories.map((c) => ({
    ...c,
    fill: categoryScoreColor(c.score),
  }));

  return (
    <section className="card">
      <div className="card-title-row">
        <h3>Aspect scores by category</h3>
        <span className="chip">{categories.length} categories</span>
      </div>
      <div className="chart-wrap chart-wrap--compact">
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={data} layout="vertical" margin={{ left: 8, right: 16 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
            <XAxis
              type="number"
              domain={[-1, 1]}
              tick={{ fill: "#94a3b8", fontSize: 11 }}
            />
            <YAxis
              type="category"
              dataKey="category"
              width={90}
              tick={{ fill: "#94a3b8", fontSize: 11 }}
            />
            <Tooltip
              contentStyle={{
                background: "#0f172a",
                border: "1px solid rgba(255,255,255,0.1)",
                borderRadius: 8,
              }}
              formatter={(value: number) => [value.toFixed(2), "Score"]}
            />
            <Bar dataKey="score" radius={[0, 4, 4, 0]}>
              {data.map((entry) => (
                <Cell key={entry.category} fill={entry.fill} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
