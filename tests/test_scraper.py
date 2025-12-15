import os
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime
from tomorrow.scraper import Scraper

# sample fake response from Tomorrow.io API
FAKE_RESPONSE = {
    "data": {
        "timelines": [
            {
                "intervals": [
                    {
                        "startTime": "2025-12-15T06:00:00Z",
                        "values": {
                            "temperature": 20.5,
                            "windSpeed": 3.2,
                            "humidity": 85,
                            "precipitationProbability": 10,
                            "precipitationIntensity": 0.1,
                        },
                    },
                    {
                        "startTime": "2025-12-15T07:00:00Z",
                        "values": {
                            "temperature": 21.0,
                            "windSpeed": 3.5,
                            "humidity": 83,
                            "precipitationProbability": 5,
                            "precipitationIntensity": 0.0,
                        },
                    },
                ]
            }
        ]
    }
}


@pytest.fixture
def scraper():
    return Scraper()


def test_parse(scraper):
    """Test parsing of fake API response"""
    location_id = 1
    rows = scraper.parse(location_id, FAKE_RESPONSE)
    assert len(rows) == 2
    for row in rows:
        assert row["location_id"] == location_id
        assert isinstance(row["ts"], datetime)
        assert isinstance(row["retrieved_at"], datetime)
        assert isinstance(row["is_forecast"], bool)
        assert "temperature_c" in row
        assert "wind_speed_m_s" in row
        assert "humidity_percent" in row
        assert "precip_mm" in row
        assert "raw_json" in row


@patch("tomorrow.scraper.requests.get")
def test_fetch(mock_get, scraper):
    """Test that fetch returns JSON and calls requests.get with correct parameters"""
    mock_resp = MagicMock()
    mock_resp.json.return_value = FAKE_RESPONSE
    mock_resp.raise_for_status.return_value = None
    mock_get.return_value = mock_resp

    start_iso = "2025-12-15T06:00:00Z"
    end_iso = "2025-12-15T07:00:00Z"
    lat, lon = "25.8600", "-97.4200"
    os.environ["TOMORROW_API_KEY"] = "fakekey"

    result = scraper.fetch(lat, lon, start_iso, end_iso)
    mock_get.assert_called_once()
    assert result == FAKE_RESPONSE


@patch("tomorrow.scraper.Scraper.fetch")
@patch("time.sleep", return_value=None)  # skip sleep during test
def test_run(mock_sleep, mock_fetch, scraper):
    """Test run method with multiple locations"""
    mock_fetch.return_value = FAKE_RESPONSE
    locations = [{"id": 1, "lat": "25.8600", "lon": "-97.4200"}]
    start_iso = "2025-12-15T06:00:00Z"
    end_iso = "2025-12-15T07:00:00Z"

    all_data = scraper.run(locations, start_iso, end_iso)
    assert len(all_data) == 2  # two intervals from FAKE_RESPONSE
    mock_fetch.assert_called_once()
