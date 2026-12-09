"""Unit tests for KPF-OS Opportunity Radar (offline mocked adapters + repair + order preservation)."""

from __future__ import annotations

from pathlib import Path

from kpf_os.radar import (
    RadarHit,
    rank_radar_hits,
    search_data_gov,
    search_hn,
    search_reddit,
    write_radar_report,
)


def test_adapters_parse_mock_payloads_cleanly() -> None:
    dg_hits = search_data_gov(
        "building permits",
        rows=2,
        fetcher=lambda _u: {
            "result": {
                "results": [
                    {
                        "title": "City Building Permits Registry",
                        "url": "https://data.gov/permits",
                        "notes": "Permit filings for contractors costing $1,500 in compliance delays.",
                        "organization": {"title": "City Dept of Buildings"},
                        "tags": [{"display_name": "permits"}],
                    }
                ]
            }
        },
    )
    assert len(dg_hits) == 1
    assert dg_hits[0].source == "data_gov"
    assert dg_hits[0].dollar_mentions == [1500.0]

    hn_hits = search_hn(
        "compliance",
        rows=2,
        fetcher=lambda _u: {
            "hits": [
                {
                    "objectID": "12345",
                    "title": "Ask HN: Contractors paying $2,000 for permit expediting?",
                    "story_text": "<p>Manual spreadsheet workaround every week.</p>",
                    "_tags": ["story", "ask_hn"],
                }
            ]
        },
    )
    assert len(hn_hits) == 1
    assert hn_hits[0].source == "hn"
    assert "news.ycombinator.com/item?id=12345" in hn_hits[0].url
    assert hn_hits[0].dollar_mentions == [2000.0]

    rd_hits = search_reddit(
        "CPSIA",
        rows=2,
        fetcher=lambda _u: {
            "data": {
                "children": [
                    {
                        "data": {
                            "title": "Being quoted $1,400 for CPC toy testing",
                            "selftext": "Amazon rejected our compliance docs again.",
                            "permalink": "/r/FulfillmentByAmazon/comments/abc/cpc/",
                            "subreddit_name_prefixed": "r/FulfillmentByAmazon",
                        }
                    }
                ]
            }
        },
    )
    assert len(rd_hits) == 1
    assert rd_hits[0].source == "reddit"
    assert rd_hits[0].community_or_org == "r/FulfillmentByAmazon"
    assert rd_hits[0].dollar_mentions == [1400.0]


def test_rank_radar_hits_repairs_consistency_and_preserves_order(tmp_path: Path) -> None:
    low_hit = RadarHit(
        source="hn",
        title="Random weekend hobby chat",
        url="https://news.ycombinator.com/item?id=1",
        snippet="Just chatting about hobbies.",
        community_or_org="",
    )
    high_hit = RadarHit(
        source="data_gov",
        title="Municipal Permit & Contractor License Violations",
        url="https://data.gov/dataset/permits",
        snippet="Contractors pay $1,200 fines when license compliance lapses due to manual filing.",
        community_or_org="Dept of Licensing",
        tags=["permits", "compliance"],
        dollar_mentions=[1200.0],
    )

    ranked = rank_radar_hits([low_hit, high_hit])
    assert ranked[0].title == high_hit.title
    assert ranked[0].evaluation.total_score > ranked[1].evaluation.total_score
    # Single radar hit lacks 3 signals, so deterministic repair should align pain_severity cleanly
    assert ranked[0].evaluation.consistency_ok is True
    assert ranked[0].repaired is True
    assert ranked[1].title == low_hit.title

    json_path, md_path = write_radar_report(tmp_path, "permits", ["data_gov", "hn"], ranked)
    assert json_path.exists()
    assert md_path.exists()
    assert "Municipal Permit & Contractor License Violations" in md_path.read_text(encoding="utf-8")
