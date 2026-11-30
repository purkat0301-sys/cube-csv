# How cube-csv was checked

The CBM arithmetic is ordinary multiplication, recomputed with `Decimal`.

- Two cartons of 120 x 80 x 50 cm produce 0.96 CBM. A unit test requires that exact result (the same carton sizes as the public DHL worked example used by dim-csv).
- Planning capacities in the table are 20GP 33.2, 40GP 67.7, 40HC 76.4 and 45HC 86.0 cubic metres. These are industry-typical planning figures, not a measurement of any one box, and they vary by carrier and equipment interchange receipt.
- `examples/load-clean.csv` loads 60 CBM into a 40HC (below 85% of 76.4). CI requires a clean report.
- `examples/load.csv` overfills a 20GP (40 CBM vs 33.2), sits tight in a 40GP (62 CBM vs 67.7), and names an unknown type. The unit tests require those three codes, and CI diffs the full output.

This is not a 3D stow plan and not a test against a live booking.
