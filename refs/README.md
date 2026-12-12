# References

PDF files are not included in this repository (publisher copyright). Papers read and what was taken from them: [docs/LITERATURE.md](../docs/LITERATURE.md).

## Open-access sources read in full

| Code | Document | Where |
|---|---|---|
| BM | Beard & McLain, *Small Unmanned Aircraft: Theory and Practice* (PUP 2012), authors' updated draft `uavbook.pdf` | link in the README of github.com/byu-magicc/mavsim_public |
| TD | Tremblay & Dessaint, World Electric Vehicle Journal 3 (2009) 289–298, doi:10.3390/wevj3020289 | mdpi.com/2032-6653/3/2/289 |

## To be read before the FC, supercapacitor and converter models are final

These are paywalled or blocked from the automated reader; the user downloads them when needed.
Until then the corresponding model blocks are marked **provisional** in [docs/MODEL.md](../docs/MODEL.md).

| Priority | Document | Needed for |
|---|---|---|
| 1 | J. C. Amphlett, R. M. Baumert, R. F. Mann, B. A. Peppley, P. R. Roberge, "Performance modeling of the Ballard Mark IV solid polymer electrolyte fuel cell, I and II", J. Electrochem. Soc. 142 (1995) 1–8 and 9–15; or J. C. Amphlett et al., "Parametric modelling of the performance of a 5-kW PEM fuel cell stack", J. Power Sources 49 (1994) 349–356 (the one cited by paper 38) | original of the FC polarization model and its parameter values |
| 1 | L. Zubieta, R. Bonert, "Characterization of double-layer capacitors for power electronics applications", IEEE Trans. Ind. Appl. 36 (2000) 199–205, doi:10.1109/28.821816 | supercapacitor model |
| 1 | A. Gong, *PhD thesis*, University of Sydney 2018, handle 2123/18912 (open access, but the repository blocks automated download) | FC/battery/SC triple hybrid for a small UAV: models and hardware-in-the-loop data from the group of papers 1, 2, 12 |
| 2 | P. Thounthong, S. Raël, B. Davat, "Energy management of fuel cell/battery/supercapacitor hybrid power source for vehicle applications", J. Power Sources 193 (2009) 376–385 (cited by paper 13) | standard FC/battery/SC active topology and FC current slope limitation |
| 2 | A. Gong, R. MacNeill, D. Verstraete, J. L. Palmer, "Analysis of a fuel-cell/battery/supercapacitor hybrid propulsion system for a UAV using a hardware-in-the-loop flight simulator", 2018 AIAA/IEEE Electric Aircraft Technologies Symposium | triple-hybrid UAV dynamics, if not already covered by the thesis |
| 3 | H. Chen, P. Pei, M. Song, "Lifetime prediction and the economic lifetime of PEM fuel cells", Applied Energy 142 (2015) 154–163 | original of the FC degradation rates used by paper 37 |
