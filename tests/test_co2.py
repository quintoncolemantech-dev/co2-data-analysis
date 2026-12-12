from analysis.co2 import load, annual_sql, annual_pandas, same


def test_sql_and_pandas_agree():
    df = load()
    assert same(annual_sql(df), annual_pandas(df))


def test_partial_years_are_excluded():
    years = annual_sql(load())
    assert (years.months == 12).all()
    assert 1958 not in set(years.Year)          # record starts in March 1958


def test_placeholders_are_not_numbers():
    df = load()
    assert not (df["Number of Days"] == -1).any()
    assert not (df["Standard Deviation"] == -9.99).any()


def test_hand_checked_year():
    # 1960 checked by hand from the 12 monthly rows in the CSV
    df = load()
    by_hand = df[df.Year == 1960].Average.sum() / 12
    assert abs(annual_sql(df).set_index("Year").loc[1960, "mean_ppm"] - by_hand) < 1e-9
