from services.fpi_country_flows import (
    _allocate_gross_flows,
    build_country_flow_payload,
    DEFAULT_COUNTRY_WEIGHTS,
)


def test_allocate_gross_flows_splits_buy_and_sell():
    rows = _allocate_gross_flows(1000.0, 800.0, DEFAULT_COUNTRY_WEIGHTS)
    assert len(rows) == len(DEFAULT_COUNTRY_WEIGHTS)
    total_invest = sum(r["invest_cr"] for r in rows)
    total_exit = sum(r["exit_cr"] for r in rows)
    assert abs(total_invest - 1000.0) < 1.0
    assert abs(total_exit - 800.0) < 1.0
    assert rows[0]["country"] == "United States"


def test_build_country_flow_payload_shape():
    payload = build_country_flow_payload()
    assert "countries" in payload
    assert "method" in payload
    assert "total_buy_cr" in payload
    if payload["countries"]:
        row = payload["countries"][0]
        assert "invest_cr" in row
        assert "exit_cr" in row
        assert "net_cr" in row
