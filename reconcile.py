# =====================================================================
# reconcile.py · Week 2 lab, Session 1
# Join exposures to policies, total by portfolio, compare with expected.md
# =====================================================================

import pandas as pd

# 1. LOAD
# Read fixtures/policies.csv and fixtures/exposures.csv with pd.read_csv.
# Keep policy_id as TEXT in both:  dtype={"policy_id": str}
policies = pd.read_csv("fixtures/policies.csv", dtype={"policy_id": str})
exposures = pd.read_csv("fixtures/exposures.csv", dtype={"policy_id": str})

# 2. JOIN
# Merge exposures (left) with policies (right) on policy_id, using:
#   how="left"              keep every exposure
#   validate="many_to_one"  crash if policies has a duplicate policy_id
#   indicator=True          adds a _merge column showing match status
left = exposures
right = policies

joined = pd.merge(left, right, how="left", validate="many_to_one", on="policy_id", indicator=True)

# 3. CHECK ROW COUNTS
# Print rows in exposures and rows after the join (both should be 10).
# Print how many rows have _merge == "both" (should be 10).
print(f"Rows in exposures: {exposures.shape[0]}")
print(f"Rows after join: {joined.shape[0]}")
print(f"Rows with _merge == 'both': {joined[joined._merge == 'both'].shape[0]}")    

# 4. TOTAL BY PORTFOLIO
# Group the joined data by portfolio, sum amount_cents, print it.
# Print the grand total of amount_cents.
portfolio_totals = joined.groupby("portfolio")["amount_cents"].sum()
print("Portfolio totals:")
print(portfolio_totals)
grand_total = joined["amount_cents"].sum()
print(f"Grand total: {grand_total}")

# 5. COMPARE WITH expected.md
expected = {"retail": 258500, "commercial": 609000, "mortgage": 2200000}
# assert each portfolio total equals its expected value
# assert the grand total == 3067500
# if all pass, print "Reconciled: pandas matches expected.md"
for portfolio, expected_total in expected.items():
    actual_total = portfolio_totals.get(portfolio, 0)
    assert actual_total == expected_total, f"Portfolio {portfolio}: expected {expected_total}, got {actual_total}"

assert grand_total == 3067500, f"Grand total: expected 3067500, got {grand_total}"

print("Reconciled: pandas matches expected.md")

import duckdb

# TODO: write a SQL query that:
#   - LEFT JOINs exposures to policies on policy_id
#   - groups by portfolio
#   - sums amount_cents AS total_cents
# Run it with duckdb.sql("...") and turn the result into a DataFrame with .df()

sql_totals = duckdb.sql("""
    SELECT
        p.portfolio,
        SUM(e.amount_cents) AS total_cents
    FROM exposures AS e
    LEFT JOIN policies AS p
        ON e.policy_id = p.policy_id
    GROUP BY p.portfolio
""").df()

#sql_totals = None   # replace None with your duckdb.sql(...).df()

print("DuckDB totals:")
print(sql_totals)

# TODO: for each portfolio in expected, find its total in sql_totals and assert
#       it equals the expected value.
#   Hint: sql_totals.set_index("portfolio")["total_cents"] gives you a lookup
#         you can use like portfolio_totals above.

totals_by_portfolio = sql_totals.set_index("portfolio")["total_cents"]

for portfolio, expected_total in expected.items():
    assert portfolio in totals_by_portfolio.index, (
        f"Missing portfolio in DuckDB results: {portfolio!r}"
    )

    actual_total = totals_by_portfolio.loc[portfolio]
    assert actual_total == expected_total, (
        f"{portfolio!r}: expected {expected_total} cents, "
        f"got {actual_total} cents"
    )

print("Reconciled: DuckDB matches expected.md")