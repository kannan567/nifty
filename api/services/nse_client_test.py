from services.nse_client import _parse_market_breadth_response


def test_parse_market_breadth_from_list():
    data = [
        {
            "marketType": "Capital Market",
            "advances": "2240",
            "declines": "926",
            "unchanged": "90",
            "stocksTraded": "3256",
        },
        {"marketType": "Derivatives Market", "advances": "10", "declines": "5"},
    ]
    parsed = _parse_market_breadth_response(data)
    assert parsed["advances"] == 2240
    assert parsed["declines"] == 926
    assert parsed["unchanged"] == 90
    assert parsed["stocks_traded"] == 3256


def test_parse_market_breadth_from_wrapped_object():
    data = {
        "marketTurnoverDetailedList": [
            {
                "marketType": "Capital Market",
                "advances": 100,
                "declines": 50,
                "unchanged": 5,
            }
        ]
    }
    parsed = _parse_market_breadth_response(data)
    assert parsed["advances"] == 100
    assert parsed["declines"] == 50
    assert parsed["unchanged"] == 5
    assert parsed["stocks_traded"] == 155


def test_parse_market_breadth_empty():
    parsed = _parse_market_breadth_response(None)
    assert parsed["advances"] is None
    assert parsed["declines"] is None
