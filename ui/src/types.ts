export type ChartPoint = {
  time: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
};

export type GlobalMarket = {
  symbol: string;
  label: string;
  last: number | null;
  previous_close: number | null;
  change_pct: number | null;
};

export type OptionStrike = {
  strike: number;
  call_oi: number;
  put_oi: number;
};

export type Signal = {
  name: string;
  category: string;
  value: string;
  score: number;
  weight: number;
  detail: string;
};

export type CategoryScore = {
  category: string;
  score: number;
  signal_count: number;
};

export type CountryFlow = {
  country: string;
  invest_cr: number;
  exit_cr: number;
  net_cr: number;
  weight_pct: number;
};

export type CountryFlowsData = {
  as_of: string;
  date: string | null;
  method: string;
  total_buy_cr: number | null;
  total_sell_cr: number | null;
  total_net_cr: number | null;
  countries: CountryFlow[];
  note: string;
};

export type MarketBreadth = {
  stocks_traded: number | null;
  advances: number | null;
  declines: number | null;
  unchanged: number | null;
  advance_decline_ratio: number | null;
  source: string;
};

export type MoveLabel =
  | "STRONG_UP"
  | "MILD_UP"
  | "FLAT"
  | "MILD_DOWN"
  | "STRONG_DOWN";

export type DashboardData = {
  as_of: string;
  disclaimer: string;
  nifty: {
    last: number | null;
    previous_close: number | null;
    prev_day_high: number | null;
    prev_day_low: number | null;
    change_pts: number | null;
    change_pct: number | null;
    chart: ChartPoint[];
  };
  bank_nifty: {
    change_pct: number | null;
  };
  vix: {
    last: number | null;
    previous_close: number | null;
    change_pct: number | null;
  };
  global_markets: GlobalMarket[];
  options: {
    pcr: number | null;
    max_call_strike: number | null;
    max_put_strike: number | null;
    max_pain: number | null;
    gift_gap_pts: number | null;
    fii_net_cr: number | null;
    dii_net_cr: number | null;
    underlying: number | null;
    source: string;
    strikes: OptionStrike[];
  };
  country_flows: CountryFlowsData;
  market_breadth: MarketBreadth;
  prediction: {
    bias: "BULLISH" | "BEARISH" | "NEUTRAL";
    confidence: number;
    score: number;
    summary: string;
    expected_gap_pts: number | null;
    today_move_label: MoveLabel;
    today_move_pct: number;
    expected_close: number | null;
    support: number | null;
    resistance: number | null;
    bullish_count: number;
    bearish_count: number;
    neutral_count: number;
    action_plan: string;
    category_scores: CategoryScore[];
    signals: Signal[];
  };
};
