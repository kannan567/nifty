from services.prediction import compute_prediction


def _bullish_inputs() -> dict:
    return dict(
        gift_gap_pts=180,
        us_sp500_pct=1.2,
        us_nasdaq_pct=0.9,
        us_dow_pct=0.8,
        nikkei_pct=0.5,
        hang_seng_pct=0.4,
        usd_inr_pct=-0.1,
        crude_pct=-0.5,
        gold_pct=-0.2,
        us_10y_pct=-0.3,
        vix=14.0,
        vix_change_pct=-3.0,
        pcr=1.45,
        fii_net_cr=2000,
        dii_net_cr=500,
        max_call_strike=24500,
        max_put_strike=24000,
        max_pain=24200,
        nifty_close=24100,
        nifty_last=24150,
        nifty_change_pct=0.35,
        bank_nifty_pct=0.4,
        prev_day_high=24200,
        prev_day_low=23900,
    )


def test_bullish_prediction_when_strong_gift_and_globals():
    result = compute_prediction(**_bullish_inputs())
    assert result.bias == "BULLISH"
    assert result.confidence > 50
    assert result.score > 0
    assert result.today_move_pct > 0
    assert result.expected_close is not None
    assert len(result.category_scores) >= 5


def test_bearish_prediction_when_weak_cues():
    result = compute_prediction(
        gift_gap_pts=-200,
        us_sp500_pct=-1.5,
        us_nasdaq_pct=-2.0,
        us_dow_pct=-1.2,
        nikkei_pct=-1.0,
        hang_seng_pct=-0.8,
        usd_inr_pct=0.4,
        crude_pct=2.0,
        gold_pct=1.0,
        us_10y_pct=1.5,
        vix=22.0,
        vix_change_pct=8.0,
        pcr=0.65,
        fii_net_cr=-2500,
        dii_net_cr=-200,
        max_call_strike=24200,
        max_put_strike=23500,
        max_pain=23800,
        nifty_close=24000,
        nifty_last=23900,
        nifty_change_pct=-0.5,
        bank_nifty_pct=-0.6,
        prev_day_high=24100,
        prev_day_low=23800,
    )
    assert result.bias == "BEARISH"
    assert result.score < 0
    assert result.today_move_pct < 0


def test_neutral_when_mixed_signals():
    result = compute_prediction(
        gift_gap_pts=10,
        us_sp500_pct=0.05,
        us_nasdaq_pct=-0.05,
        us_dow_pct=0.0,
        nikkei_pct=0.1,
        hang_seng_pct=-0.1,
        usd_inr_pct=0.0,
        crude_pct=0.1,
        gold_pct=0.0,
        us_10y_pct=0.0,
        vix=15.0,
        vix_change_pct=0.0,
        pcr=1.0,
        fii_net_cr=50,
        dii_net_cr=-30,
        max_call_strike=None,
        max_put_strike=None,
        max_pain=None,
        nifty_close=24000,
        nifty_last=24010,
        nifty_change_pct=0.04,
        bank_nifty_pct=0.0,
        prev_day_high=24100,
        prev_day_low=23900,
    )
    assert result.bias == "NEUTRAL"
