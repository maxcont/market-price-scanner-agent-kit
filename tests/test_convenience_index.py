from src.services.convenience_index import add_convenience_index
import pandas as pd


def test_lower_price_gets_lower_index():
    df = pd.DataFrame(
        {
            "price": [1000.0, 5000.0],
            "mileage": [10000, 10000],
            "year": [2020, 2020],
        }
    )
    result = add_convenience_index(df)
    assert result.loc[0, "convenience_index"] < result.loc[1, "convenience_index"]
