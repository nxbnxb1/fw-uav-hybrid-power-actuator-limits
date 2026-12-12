# Fixed-wing UAV with fuel cell + battery + supercapacitor under actuator limits

*Nghiên cứu tối ưu điều khiển UAV cánh bằng dùng pin nhiên liệu + ắc quy + siêu tụ, có xét giới hạn cơ cấu chấp hành (góc lệch và tốc độ lệch của cánh lái, lực đẩy, giới hạn công suất/dòng/tốc độ biến thiên của các nguồn) để hoàn thành chuyến bay mà không rơi vào bão hòa làm việc điều khiển khó khăn, không mượt.*

## Idea
Optimal control of a fixed-wing UAV powered by a fuel cell, a battery and a supercapacitor that keeps every actuator — control surfaces, throttle, and each power source — away from saturation for the whole flight. Step 1 (this commit): choose and implement a standard model.

## Repository contents
| Path | Content |
|---|---|
| [docs/MODEL.md](docs/MODEL.md) | Model choice, equations by source, status of each block (standard / design) |
| [docs/LITERATURE.md](docs/LITERATURE.md) | Papers read in full, what is used from each, and which were not used and why |
| [refs/README.md](refs/README.md) | Sources (no PDFs) and the primary sources still to be read |
| [config/](config) | Aerosonde parameters (BM App. E) and hybrid power-system parameters, each value with its source |
| [sim/](sim) | 6-DOF aircraft, propulsion, actuators, battery, fuel cell, supercapacitor, power train, trim, baseline autopilot |
| [scripts/run_check.py](scripts/run_check.py) | Trim table and closed-loop check mission |
| [results/](results) | Output of `run_check.py` |

## Run
```
pip install numpy scipy matplotlib tomli
python scripts/run_check.py
```

## Principles
- A reference is cited only after its full text was read, and only for what it contains.
- Every configuration value carries its source, or is marked DESIGN.
- Every result in the repository is produced by code in the repository.

## Main sources
- R. W. Beard, T. W. McLain, *Small Unmanned Aircraft: Theory and Practice*, Princeton University Press 2012; authors' updated draft (2 Oct 2025).
- O. Tremblay, L.-A. Dessaint, World Electric Vehicle Journal 3 (2009) 289–298, doi:10.3390/wevj3020289.
- A. T. Y. Gong, PhD thesis, University of Sydney 2018, hdl:2123/18912 (fuel-cell curve, supercapacitor values).
- L. Zubieta, R. Bonert, IEEE Trans. Ind. Appl. 36 (2000) 199–205 (supercapacitor model).
- P. Thounthong, S. Raël, B. Davat, J. Power Sources 193 (2009) 376–385 (limits of the hybrid sources).
