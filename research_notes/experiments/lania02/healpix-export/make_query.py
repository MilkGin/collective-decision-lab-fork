"""Build a read-only GoogleSQL example from synthetic test polygons.

The area of a right spherical octant supplies the database sphere convention.
Run locally from the directory with the generated CSVs. No service access.
"""

import csv
from pathlib import Path


def query():
    values = []
    with open("geometry_fixture_256.csv", encoding="ascii", newline="") as f:
        for row in csv.DictReader(f):
            if row["segments_per_edge"] not in {"1", "4"}:
                continue
            wkt = row["wkt_lon_lat_deg"].replace("'", "''")
            values.append(
                f"    STRUCT({int(row['nside'])} AS nside, {int(row['ring_id'])} AS ring_id, "
                f"{int(row['segments_per_edge'])} AS steps, "
                f"{float(row['area_over_true']):.12f} AS expected_ratio, '{wkt}' AS wkt)"
            )
    if len(values) != 54:
        raise ValueError("expected two sets of 27 synthetic polygons")
    return """-- Standard SQL / BigQuery. Synthetic reference inputs only. No customer data.
-- 27 selected examples per setting. The expected area ratios use a unit sphere.
-- The query has not been run on a cloud warehouse. Compare observed with expected ratios.
WITH fixture AS (
  SELECT * FROM UNNEST([
""" + ",\n".join(values) + """
  ])
), sphere AS (
  SELECT 8.0 * ST_AREA(ST_GEOGFROMTEXT('POLYGON ((0 0, 90 0, 0 90, 0 0))')) AS area
), normalized AS (
  SELECT f.nside, f.ring_id, f.steps, f.expected_ratio,
         ST_AREA(ST_GEOGFROMTEXT(f.wkt)) * (12.0 * f.nside * f.nside) / s.area AS observed_ratio
  FROM fixture AS f CROSS JOIN sphere AS s
)
SELECT *, ABS(observed_ratio - expected_ratio) AS engine_difference,
       ABS(observed_ratio - 1.0) > 0.01 AS exceeds_area_tolerance
FROM normalized
ORDER BY steps, ring_id
"""


if __name__ == "__main__":
    Path("bigquery_example.sql").write_text(query(), encoding="ascii")
