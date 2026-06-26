import { CategoryBreakdown } from "./CategoryBreakdown";
import { CountryFlowChart } from "./CountryFlowChart";
import { GlobalMarketsPanel } from "./GlobalMarketsPanel";
import { Loader } from "./Loader";
import { MarketBreadthCard } from "./MarketBreadthCard";
import { NiftyChart } from "./NiftyChart";
import { OptionChainSummary } from "./OptionChainSummary";
import { PredictionCard } from "./PredictionCard";
import { PreMarketChecklist } from "./PreMarketChecklist";
import { SignalGrid } from "./SignalGrid";
import { useMarketDashboard } from "../hooks/useMarketDashboard";

export function Dashboard() {
  const { data, isLoading, isError, error, refetch, isFetching } = useMarketDashboard();

  if (isLoading) {
    return <Loader fullPage message="Loading dashboard…" />;
  }

  if (isError || !data) {
    return (
      <div className="page-state error">
        <p>Failed to load dashboard.</p>
        <p className="error-detail">{(error as Error)?.message ?? "Unknown error"}</p>
        <button type="button" onClick={() => refetch()}>
          Retry
        </button>
      </div>
    );
  }

  const updated = new Date(data.as_of).toLocaleString("en-IN");

  return (
    <div className="dashboard">
      <header className="topbar">
        <div>
          <p className="eyebrow">Nifty Signal Dashboard</p>
          <h1>Today&apos;s movement bias</h1>
          <p className="subtitle">
            20+ signals · GIFT · globals · macro · VIX · PCR · OI · max pain · FII/DII · Bank Nifty · technicals
          </p>
        </div>
        <div className="topbar-actions">
          {isFetching && (
            <span className="refresh-indicator" role="status" aria-live="polite">
              <span className="refresh-indicator-spinner" aria-hidden="true" />
              Updating…
            </span>
          )}
          <span className="updated mono">Updated {updated}</span>
          <button type="button" onClick={() => refetch()} disabled={isFetching}>
            {isFetching ? "Refreshing…" : "Refresh"}
          </button>
        </div>
      </header>

      <div className="layout-grid">
        <div className="main-column">
          <PredictionCard
            prediction={data.prediction}
            nifty={data.nifty}
            vix={data.vix}
          />
          <NiftyChart chart={data.nifty.chart} last={data.nifty.last} />
          <MarketBreadthCard breadth={data.market_breadth} />
          <CountryFlowChart flows={data.country_flows} />
          <CategoryBreakdown categories={data.prediction.category_scores} />
          <SignalGrid signals={data.prediction.signals} />
        </div>

        <aside className="side-column">
          <PreMarketChecklist data={data} />
          <GlobalMarketsPanel markets={data.global_markets} />
          <OptionChainSummary
            strikes={data.options.strikes}
            pcr={data.options.pcr}
            maxCall={data.options.max_call_strike}
            maxPut={data.options.max_put_strike}
            maxPain={data.options.max_pain}
            fiiNet={data.options.fii_net_cr}
            diiNet={data.options.dii_net_cr}
            underlying={data.options.underlying}
          />
        </aside>
      </div>

      <footer className="disclaimer">{data.disclaimer}</footer>
    </div>
  );
}
