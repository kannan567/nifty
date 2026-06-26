import type { DashboardData } from "../types";

type Props = {
  data: DashboardData;
};

const CHECKLIST = [
  {
    key: "gift",
    label: "GIFT / implied gap",
    getDone: (d: DashboardData) => d.options.gift_gap_pts !== null,
  },
  {
    key: "global",
    label: "US, Asia & macro (8 markets)",
    getDone: (d: DashboardData) =>
      d.global_markets.filter((m) => m.last !== null).length >= 5,
  },
  {
    key: "vix",
    label: "India VIX",
    getDone: (d: DashboardData) => d.vix.last !== null,
  },
  {
    key: "pcr",
    label: "PCR & OI strikes",
    getDone: (d: DashboardData) => d.options.pcr !== null,
  },
  {
    key: "maxpain",
    label: "Max pain level",
    getDone: (d: DashboardData) => d.options.max_pain !== null,
  },
  {
    key: "fii",
    label: "FII / DII flows",
    getDone: (d: DashboardData) =>
      d.options.fii_net_cr !== null || d.options.dii_net_cr !== null,
  },
  {
    key: "bank",
    label: "Bank Nifty sector cue",
    getDone: (d: DashboardData) => d.bank_nifty.change_pct !== null,
  },
  {
    key: "technical",
    label: "Prev day high / low",
    getDone: (d: DashboardData) =>
      d.nifty.prev_day_high !== null && d.nifty.prev_day_low !== null,
  },
  {
    key: "prediction",
    label: "Full composite prediction",
    getDone: (d: DashboardData) => d.prediction.signals.length >= 10,
  },
];

export function PreMarketChecklist({ data }: Props) {
  const doneCount = CHECKLIST.filter((item) => item.getDone(data)).length;

  return (
    <section className="card checklist-card">
      <div className="card-title-row">
        <h3>All aspects checklist</h3>
        <span className="chip">
          {doneCount}/{CHECKLIST.length} loaded
        </span>
      </div>
      <ul className="checklist">
        {CHECKLIST.map((item) => {
          const done = item.getDone(data);
          return (
            <li key={item.key} className={done ? "done" : "pending"}>
              <span className="check-icon">{done ? "✓" : "○"}</span>
              {item.label}
            </li>
          );
        })}
      </ul>
      <p className="checklist-note">
        Prediction weighs pre-market, global, macro, volatility, options, flows,
        sector & technical signals. Confirm in first 15 min before trading.
      </p>
    </section>
  );
}
