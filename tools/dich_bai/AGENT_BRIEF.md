# Brief: translate one paper PDF to Vietnamese, keeping the original layout

Root: the group member's local working folder (not in the repo) holding `bản gốc/` and `bản vi/`; the scripts live in the repo at `tools/dich_bai/`, copy them to `_code/` in that folder. Originals: `bản gốc/NN.pdf` (never modify). Finished translations: `bản vi/NN_vi.pdf`.
(If a new paper is dropped loose in the root, the orchestrator moves it to `bản gốc/` when done.)
Tools: Python venv `_code/.venv/bin/python` (PyMuPDF installed; if missing: `/usr/bin/python3 -m venv _code/.venv && _code/.venv/bin/pip install pymupdf`).
Shared scripts: `_code/extract.py`, `_code/render.py`, `_code/dump_blocks.py`.
Your work dir: `_code/pNN/` (NN = your paper number). Put EVERY file you create there (configs, json, png checks, script copies). Final output: `_code/pNN/NN_vi.pdf` (the orchestrator copies it to `bản vi/`).
Finished examples (config.json + trans_vi.json, plus adapted script copies where the layout needed it), by publisher layout:
- Elsevier old (AdvCaecilia fonts, Int J Hydrogen Energy ≤2022): p19, p27, p28, p34
- Elsevier old Energy (AdvOT fonts): p31
- Elsevier new (CharisSIL + STIX): p20, p21, p22, p29, p32, p35, p37
- Nature / Scientific Reports (MinionPro + Corbel, headings inside body blocks): p24, p25
- Wiley (AdvOT, vertical "Downloaded from" strip): p36
- IEEE LaTeX (NimbusRomNo9L, drop cap, small-caps headings): p38
Start by copying the closest example's config and scripts.

## Method (overlay translation)
1. `extract.py in.pdf src.json config.json` lists translatable text blocks (id = "page:block") as HTML (inline math kept with <i>/<sub>/<sup>, Elsevier "Adv" symbol fonts are mapped to Unicode).
2. You translate each block's paragraphs → `trans_vi.json` = {id: [html paragraphs]} (same ids, same paragraph count per id).
3. `render.py in.pdf src.json trans_vi.json out.pdf` removes the original text of those blocks only and draws the Vietnamese HTML into the same box (auto-shrinks font if needed; it prints shrunk blocks). Figures, tables, display equations, images stay untouched.

## Step by step
1. Dump blocks to see ids/fonts/positions: `_code/.venv/bin/python _code/dump_blocks.py NN.pdf > _code/pNN/blocks.txt` and render a few original pages to PNG (`page.get_pixmap(dpi=80)`) and look at them (Read tool shows images).
2. Write `_code/pNN/config.json` with `skip` (block ids NOT to translate) and optionally `force` ({id: kind}), `body_sizes`, `merge_sizes` (sizes whose one-line blocks should be merged into paragraphs, e.g. abstracts set line by line), `skip_fonts` (e.g. running header fonts), `min_words`. Run extract and inspect the list of what will be translated (print id, kind, first 120 chars). Iterate until correct.
   - DO translate: title, highlights, abstract, section headings, body paragraphs, figure/table captions ("Fig. 3." → "Hình 3.", "Table 2" → "Bảng 2"), nomenclature descriptions only if they're running text (if it's a table-like nomenclature list, skip it), appendix text, acknowledgments, declarations.
   - DO NOT translate (put in skip): anything inside figures; table contents incl. table header rows; display equations and equation fragments; references/bibliography; author names, affiliations, emails, journal header/footer, page numbers, running heads, article-info/dates/received/accepted, keywords lists, DOI/copyright lines, licence boxes, CRediT/data availability boilerplate may be translated or skipped (your call, keep it simple).
   - If extraction for this publisher needs code changes (different symbol fonts, heading detection, etc.), copy `extract.py`/`render.py` into `_code/pNN/` and modify the copy only. Never edit the shared scripts.
   - Check the inline math in src.json looks right (Greek letters, =, +, −, sub/sup). Newer Elsevier (CharisSIL/STIX) and LaTeX PDFs already use Unicode, the map for "Adv" fonts lives in extract.py FONTMAP.
3. Translate. Write `trans_vi.json` via a Python script with json.dump(ensure_ascii=False); verify ids and paragraph counts match src.json. For long papers translate in several passes (e.g. per page range), appending to the dict.
   Rules: keep all HTML tags and inline math exactly; keep citations [12], numbers and decimal points as in the original (do NOT switch to decimal commas); "Eq. (5)" → "Phương trình (5)", "Fig." → "Hình", "Table" → "Bảng", "Section 3" → "Mục 3"; keep acronyms (UAV, MPC, PEMFC, SOC, PV, FC, EMS, MPPT, DC/DC, etc.). Academic Vietnamese, concise (text must fit the same box). Blocks are page/column fragments: a block can start/end mid-sentence; split the Vietnamese at a matching point so blocks read correctly in order. Fix obvious English typos silently.
4. Render to `_code/pNN/NN_vi.pdf`. Then render EVERY page to PNG at ~90 dpi and look at each one. Check: no leftover English body text that should be translated, no text overlapping figures/tables/equations, no missing text, no text drawn white on white or black on black (render uses the block's dominant colour), no heavy shrink (scale < 0.8 means something is off, e.g. a block too small: consider merging or forcing kinds). Fix and re-render until clean.

## Known pitfalls (learned on papers 19–38)
- Already handled in the shared scripts: whitespace-only spans in other fonts (word spaces drawn in Helvetica/LMRoman/GlyphLessFont) are dropped; brace-only lines are dropped from text blocks; config `lines` keeps only chosen lines of a block (when a paragraph block also contains an equation); boxes are clipped at the next block of the same column; headings/title get bold; fonts are subset on save (without this files grow to ~100 MB).
- Equation braces or fraction bars inside a text block get erased with it → use `lines` or skip, and check every equation in the render.
- Numbered/bulleted lists with hanging indent get split per line → merge them (see p28/p35/p37 extract/render copies for list + hanging-indent support).
- Nature/Scientific Reports: section headings sit inside the body block → split them out (see p24/p25).
- Table caption and table contents can be one block → add a separate caption block (see p32 add_tablecaps.py).
- Tiny inline fractions/roots: rewrite inline (∂f/∂s) and cover the old fraction bar (see p21 `erase`, p22 patches.json).
- Python 3.9 chokes on .py files with very long Vietnamese string lines ("Non-UTF-8 code" error): write translations as JSON files, or exec(compile(open(f, encoding='utf-8').read(), f, 'exec')).
- Keep numbers exactly as in the original (decimal points, not commas).
- zsh does not word-split `$VAR`; use config.json instead of passing ids on the command line.
- Abstract/highlights are often one block per line → set `merge_sizes` to that font size so they merge.
- Table header rows and caption blocks inside table areas get picked up as paragraphs → skip them.
- Single-line paragraph fragments around inline formulas are fine; keep their Vietnamese about the same length.
- Inline sqrt from Adv fonts becomes "√( ... )".

## Glossary (use consistently)
energy management (strategy) = (chiến lược) quản lý năng lượng; trajectory tracking = bám quỹ đạo; path planning = lập kế hoạch đường bay; hybrid electric = điện lai; hybrid power system = hệ thống nguồn lai; fixed-wing UAV = UAV cánh cố định; fuel cell = pin nhiên liệu; battery = ắc quy; supercapacitor = siêu tụ điện; photovoltaic/solar panel = tấm quang điện/pin mặt trời; hydrogen consumption = tiêu thụ hydro; equivalent consumption minimization strategy = chiến lược tối thiểu hóa tiêu thụ tương đương (ECMS); model predictive control = điều khiển dự báo mô hình (MPC); prediction horizon = tầm dự báo; reinforcement learning = học tăng cường; deep Q-network = mạng Q sâu; reward = phần thưởng; agent = tác tử; fuzzy logic = logic mờ; rule-based = dựa trên luật; state of charge = trạng thái sạc (SOC); demand power = công suất yêu cầu; power allocation/split = phân bổ/chia công suất; degradation = suy giảm; lifetime = tuổi thọ; endurance = thời gian bay; range = tầm bay; flight profile/mission profile = biên dạng bay/hồ sơ nhiệm vụ; take-off/climb/cruise/descent/landing = cất cánh/leo/bay bằng/hạ độ cao/hạ cánh; lift/drag/thrust = lực nâng/lực cản/lực đẩy; angle of attack = góc tấn; propeller = cánh quạt; motor = động cơ; converter = bộ biến đổi; bus voltage = điện áp bus; efficiency = hiệu suất; optimization = tối ưu hóa; objective/cost function = hàm mục tiêu/hàm chi phí; constraint = ràng buộc; simulation = mô phỏng; experiment = thực nghiệm; hardware-in-the-loop = phần cứng trong vòng lặp (HIL).

## Clean up when done
Delete everything in `_code/pNN/` except: config.json, trans_vi.json, adapted script copies (extract.py, render.py, fix_src/patch/post scripts that src.json or the render depends on) and the final NN_vi.pdf (the orchestrator removes that after copying). No PNGs, no src.json, no blocks dumps, no translation-source .py files.

## Report back (short)
Output path, pages, number of blocks translated, anything you skipped on purpose that the user might expect translated, remaining visual issues (be honest — say which pages you actually looked at).
