from src.models.listing import Listing
from src.services.price_stats import calculate_price_stats


def test_calculate_price_stats():
    listings = [
        Listing(source="x", title="a", price=10),
        Listing(source="x", title="b", price=20),
        Listing(source="x", title="c", price=None),
    ]

    stats = calculate_price_stats(listings)

    assert stats["count"] == 2
    assert stats["min_price"] == 10
    assert stats["max_price"] == 20
    assert stats["avg_price"] == 15
    assert stats["median_price"] == 15
