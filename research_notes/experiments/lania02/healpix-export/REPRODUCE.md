# Reproducing the HEALPix export experiment

All coordinates in this directory are generated from HEALPix pixel indices. The scripts require no customer records, cloud credentials or database connection. They run locally. The SQL example has only been parsed offline.

## Quick checks

From the repository root, set up Python 3.12 with the pinned dependencies. The tested interpreter was CPython 3.12.14. The pyproj wheel used PROJ 9.8.1.

~~~sh
cd research_notes/experiments/lania02/healpix-export
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v test_geometry
~~~

The six tests cover the sample-size calculation, a full scan at resolution 32, the reference table, all 135 test polygons, an unchanged-edge control and the SQL syntax. SQLGlot checks one BigQuery SELECT with 54 input structures. This does not verify the behavior of a live service.

## Full rebuild in an empty directory

Start in the experiment directory with the environment above active. Each program writes relative to the current working directory.

~~~sh
src=$PWD
out=$(mktemp -d)
cd "$out"
python "$src/geometry.py"
python "$src/make_query.py"
python "$src/figure.py"
python "$src/test_geometry.py" -v
~~~

The first command that runs Python evaluates 20 combinations of resolution and sampling density. No random draws enter the calculations. See the [Astropy boundary interface](https://docs.astropy.org/projects/astropy-healpix/en/stable/boundaries.html) for the meaning of its step parameter. Binary64 rounding and WKT formatting can depend on the numerical libraries. Compare floating-point results with tolerance and test the counts separately. The tests allow an absolute difference of $10^{-8}$ between two evaluations of the normalized area.

| Output | Contents |
|---|---|
| [geometry_results.csv](geometry_results.csv) | Full-grid statistics at four resolutions and five segment counts |
| [geometry_fixture_256.csv](geometry_fixture_256.csv) | 27 selected cells at each of five segment counts with closed WKT polygons |
| [geometry_controls.csv](geometry_controls.csv) | Uncompressed text size and an equal-arc subdivision control on those cells |
| [bigquery_example.sql](bigquery_example.sql) | Standalone test data for 1 and 4 segments per edge |
| [paper/geometry.pdf](paper/geometry.pdf) | Vector figure drawn from the reference tables |

## Area, indexing and detection

For each resolution $N$ in 32, 64, 128 and 256, we visit all $M=12N^2$ cells in 0-based RING order. A NESTED input must first be converted. For each edge we use 1, 2, 3, 4 or 8 subarcs. We sample the original HEALPix boundary with `HEALPix.boundaries_lonlat` and join consecutive sampled vertices by short great-circle arcs. After mapping vertices into unit vectors, we normalize their arithmetic mean to obtain a common fan center. Each signed spherical triangle contributes twice the arctangent with arguments given by the determinant and one plus the three pairwise dot products. We sum before taking the absolute value to obtain $G$. We compare $G$ with $A=4\pi/M$.

- The threshold is the strict test $|G/A-1|>0.01$. Columns ending in `_pct` use percentage units. The density comparison holds the original positive count fixed, so its relative change is $A/G-1$.
- The four-corner check compares the computed failure set with the one predicted by [the earlier analysis](https://github.com/lania02/collective-decision-lab/blob/beedeb3d2d1f11f8ad42d727d2370faa47233ff3/research_notes/experiments/raederhans/healpix-area/paper/healpix-area.tex#L323-L330). The northern indices are 0, 1, 2, 3, 13, 16, 19 and 22. Their southern partners are $M-1-i$. The 11 controls are selected near those cells and on the equator. The controls are not a representative sample.
- The probability of missing all $k$ failing cells in $b$ draws without replacement is $\binom{M-k}{b}/\binom{M}{b}$. We compute the equivalent product over $k$ terms. At $N=256$ with four corners, 1,000 draws miss all 16 with probability 0.9798476365. The smallest sample with a hit probability of at least 95% is 134,282. Both sampling columns are blank when the scan has no failing cell.

## Export controls and interpretation

We serialize each selected cell as a WKT ring of longitude and latitude pairs in degrees, each coordinate written to 15 significant digits. Each ring includes its closing point. We independently evaluate those coordinates with `pyproj.Geod(a=1, b=1)` on the unit sphere and compare the result to the full-grid calculation. This tests a second area routine with the same source coordinates.

In [geometry_controls.csv](geometry_controls.csv), `native_wkt_bytes` is the sum of ASCII payload lengths over 27 cells after sampling the **original** boundaries. The total rises from 3,130 bytes at one segment to 11,969 at four. These totals exclude CSV framing, database encoding, compression, indexes and transport. The position of the cells and the coordinate format affect the ratio.

The three `split_geodesic_` columns instead start from the exported four corners and call `Geod.npts` along each existing great-circle arc. All 16 initial failures remain at every tested subdivision. The maximum change in $G/A$ stays below $6\times10^{-11}$. This control distinguishes recovering curved-edge information from interpolating an already simplified polygon.

The SQL sample normalizes by eight times the area of a right spherical octant. This cancels a common spherical radius. The `engine_difference` column compares the polygon area ratio with the local spherical reference. The `exceeds_area_tolerance` flag compares the engine output with the analytic HEALPix area. An engine can agree with the reference and still report an area outside the tolerance. Check the [default WKT semantics](https://docs.cloud.google.com/bigquery/docs/geospatial-data) when adapting this example.

The four tested resolutions all satisfy the chosen threshold at four segments per original edge. The scan does not establish a universal segment count or a bound on intersection, flux or forecast error.

## Boundary repair and numerical proof checks

In the empty output directory above, with the same src variable, run

~~~sh
python -I -B "$src/check_bounds.py"
python -B "$src/geo_hybrid.py"
python -B "$src/geo_edge_control.py"
~~~

[check_bounds.py](check_bounds.py) uses fractions to check the printed inequalities in the two proofs. It takes the standard rational enclosure for pi as input. The argument requires the four-corner classification and polar lemma at the cited revision of contribution 15.

[geo_hybrid.py](geo_hybrid.py) computes all four-corner polygons, replaces 1,520 in rings 1 through 19 and uses ten vertices for each of 160 transition cells in ring 20. Check the counts, maxima and signed means in [geometry_hybrid.csv](geometry_hybrid.csv). The increment counts additional coordinates per polygon record, excluding closure.

[geo_edge_control.py](geo_edge_control.py) starts afresh, samples the original edges of the sixteen failures and matches each of the 56 distinct edges to both incident cells by its two rounded unit vectors. The data in [geometry_edge_control.csv](geometry_edge_control.csv) should show 0 initial failures remaining and 32 new ones in every run. All scripts operate on synthetic coordinates.

## Manuscript build

Run these commands from the experiment directory with TeX Live, pdfLaTeX and the supplied vector figure. The bibliography is inline.

~~~sh
cd paper
build=$(mktemp -d)
cp main.tex geometry.pdf "$build/"
cd "$build"
for pass in 1 2 3; do
    pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex || exit 1
done
~~~

The preprint source archive needs only main.tex and geometry.pdf at its root. The compiled manuscript is for review. Supply approved names and affiliations in the AuthorLine macro before posting. Check the contribution credits, references, AI statement and data terms with all authors.
