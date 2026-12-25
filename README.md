# Supersonic Nozzle Thrust Test Stand

Predicting and measuring the thrust of small 3D-printed converging-diverging nozzles, and checking how well quasi-1D isentropic theory holds up on real hardware.

Final project for **ME 3250 Compressible Flow**, University of Vermont, Fall 2026.
Team: Noah Fowler, Thomas Michaelson, Linwood Smith.

<img width="3024" height="4032" alt="IMG_1423" src="https://github.com/user-attachments/assets/cb9678a4-d26a-4de6-b47b-12c25bdec007" />

## Summary

We designed five nozzles for an 80 psig air supply (an under-expanded, a perfectly expanded, and an over-expanded design, with 5° and 15° diverging half-angles), printed them, and measured thrust on a strain-gauge stand built from a modified kitchen scale. Schlieren imaging was used to look at each exhaust plume.

The isentropic model predicts a maximum thrust of 2.39 N for the perfectly expanded nozzle. Every printed nozzle came in below its prediction, at **62.6% to 87.7%** of the predicted thrust. With the 5° lip, thrust went *down* as the diverging section got longer, so the perfectly expanded nozzle lost to the under-expanded one. That is the opposite of what the ideal model predicts.

Our explanation is surface roughness from the printer's layer lines, which costs more thrust the longer the diverging section is.

## Results

Measured and predicted thrust at 80 psig (5° values are the mean of 3 trials, 15° values are a single trial):

| Nozzle | A<sub>e</sub>/A<sub>t</sub> | 5° predicted (N) | 5° measured (N) | 5° % of predicted | 15° predicted (N) | 15° measured (N) | 15° % of predicted |
|---|---|---|---|---|---|---|---|
| Under-expanded | 1.000 | 2.282 | 1.961 | 85.9 | 2.282 | 2.001 | 87.7 |
| Perfectly expanded | 1.524 | 2.383 | 1.739 | 73.0 | 2.347 | 1.765 | 75.2 |
| Over-expanded | 2.560 | 2.257 | 1.412 | 62.6 | 2.215 | 1.902 | 85.9 |

Predictions include a conical divergence factor, (1 + cos α) / 2, applied to the momentum thrust.

### Key findings

- **Trend:** For the 5° lip, thrust decreased as area ratio increased. Trial-to-trial standard deviation was 0.034 N or less, so the trend is real and not noise.
- **Sanding test:** Hand-sanding the diverging section of the 5° perfectly expanded nozzle raised thrust from 1.765 N to 1.844 N (about +4.4% over the reading immediately before, or about +6% over the three-trial mean). One trial, one nozzle.
- **Schlieren:** Both "perfectly expanded" nozzles still showed shock diamonds, so the printed nozzles were not actually expanding the flow to ambient pressure. The 15° versions looked like over-expanded jets, which suggests the printed area ratio was larger than designed.
- **Throat Reynolds number:** about 1.7 × 10<sup>5</sup>, so the boundary layer is thin and the layer lines can reach into the faster-moving flow.
- **Over-expanded nozzle:** Its ideal exit pressure is 40% of ambient, right at the common separation criterion, so flow separation likely contributed. We could not see inside the nozzle to confirm.

The results do not show the isentropic theory is wrong. They show that real nozzles at this scale have losses the ideal model leaves out.

## Design

All nozzles share a 1 mm throat radius (2 mm diameter), so only the exit area and diverging angle change.

| Quantity | Value |
|---|---|
| Supply pressure | 80 psig (94.7 psia) |
| Pressure ratio P<sub>0</sub>/P<sub>a</sub> | 6.44 |
| Ideal exit Mach number | 1.875 |
| Ideal area ratio | 1.524 |
| Ideal exit radius | 1.23 mm |
| Choked mass flow | 4.84 g/s |
| Ideal thrust | 2.39 N |

The under-expanded nozzle (A<sub>e</sub>/A<sub>t</sub> = 1.00) is a converging nozzle with the exit at the throat. The over-expanded nozzle (A<sub>e</sub>/A<sub>t</sub> = 2.56) would need about 224 psig to be perfectly expanded.

Nozzles were modeled in Onshape and printed on a Bambu Lab P1S in PLA Tough+. Print tolerance was about ±0.1 mm at best, which is significant for a 1 mm throat radius. We chose a 5° lip to spread the diverging section over more layer lines, and also printed 15° versions for comparison.

## Test stand

- A household strain-gauge kitchen scale (1 g resolution) with the housing and measuring plate removed, and a hole drilled through the plate for the air line.
- A pressure regulator and gauge sit on the plate, and the nozzle threads directly into the regulator so the gauge reads pressure right at the nozzle inlet.
- Building air feeds a buffer tank, then semi-rigid pneumatic tubing to the regulator.
- The nozzle points up so thrust pushes into the scale.

The stand went through three air-supply designs. A thick flexible tube acted like a leg and gave artificially low readings. A thinner tube ballooned under pressure and produced negative readings. About 10 psi was lost through the tubing, which is why the regulator moved onto the scale. Semi-rigid pneumatic tubing finally fixed it.

**Procedure for each test:** thread the nozzle into the regulator (set to 80 psi), tare the scale, confirm the reading with a 200 g mass, open the tank valve, check that the gauge reads 80 psi, and record once the reading is steady. Each 5° nozzle was tested three times and averaged. The 15° nozzles got one trial each.

## Analysis code

`analysis.py` (Python, NumPy, Matplotlib) does the following:

1. Finds the exit Mach number and ideal area ratio for a given supply pressure.
2. Computes choked mass flow and predicted thrust (momentum plus pressure terms) for any area ratio.
3. Applies the conical divergence factor for each lip angle.
4. Compares predictions with the measured scale readings and produces the plots.

```bash
pip install numpy matplotlib
python analysis.py
```

## Limitations and what we would change

- The scale reads to 1 g (about 0.01 N), and the regulator gauge accuracy is unknown. A gauge reading 5 psi high would lower the actual thrust of every nozzle by about 5%.
- The supply hose can still carry some load into the scale depending on how it sits.
- Only one trial was run for the 15° nozzles and the sanded nozzle.
- We never measured the printed throat and exit diameters, so predictions use the design area ratios, not the real ones, A 0.05 mm print error changes the throat area and thrust by about 10%.
- The lab air supply could feed about 8.13 g/s, so the throat radius could be scaled up by about 1.3. A bigger nozzle makes the layer lines smaller compared with the flow and raises the thrust relative to the scale's resolution.
- Next steps: print at higher resolution or machine the nozzles, polish the diverging section, measure the printed geometry, run more trials, and swap the scale for a load cell.

## Repository layout

```
.
├── README.md
├── analysis.py
├── cad/                  # nozzle CAD (Onshape link or STEP/STL files)
├── figures/              # plots, setup photos, schlieren images
└── report/
    └── ME_3250_Final_Project_Report.pdf
```

## References

1. J. D. Anderson, *Modern Compressible Flow: With Historical Perspective*, 3rd ed., McGraw-Hill, 2003.
2. G. P. Sutton and O. Biblarz, *Rocket Propulsion Elements*, 9th ed., Wiley, 2017.
3. L. E. Morrisette and T. J. Goldberg, *Turbulent-flow separation criteria for overexpanded supersonic nozzles*, NASA technical report, 1978.

## Acknowledgments

Thanks to Professor W. Louisos for the course and guidance, and to Morgan, Issac, and Callum for the use of their schlieren imaging setup.
