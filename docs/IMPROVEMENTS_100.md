# 100 Improvements Implemented — GitHub Profile & ByteOn-WinRust

This ledger records all 100 concrete improvements implemented across `alimul-avro/alimul-avro` (GitHub Profile README & automation) and `alimul-avro/ByteOn-WinRust` (flagship WinRust telemetry mod documentation).

## A. Visual Identity & Custom SVG Assets (1–15)

1. Created custom dark-mode hero SVG (`assets/hero-dark.svg`) tailored to Alimul Avro's engineering brand.
2. Created custom light-mode hero SVG (`assets/hero-light.svg`) for crisp readability on GitHub light theme.
3. Wired `<picture>` with `prefers-color-scheme` media queries so the hero automatically switches between dark and light themes.
4. Added subtle geometric technical grid texture to hero SVGs to evoke systems engineering precision.
5. Added dual radial ambient accent glows (cyan & emerald) in `hero-dark.svg`.
6. Added top full-width multi-stop gradient accent bar (`#38bdf8` → `#818cf8` → `#34d399`).
7. Added top-left live status badge pill (`OFFLINE-FIRST · NATIVE SYSTEMS`) with emerald indicator dot.
8. Added top-right `BYTEON // TELEMETRY` mini sparkline card in the hero SVG as a signature nod to the ByteOn ecosystem.
9. Added four bottom capability pills (`Rust · C++ · C#`, `Flutter · Dart · SQLite`, `Windows & Android`, `English & বাংলা UX`).
10. Added custom dark-mode footer SVG (`assets/footer-dark.svg`) with matching bottom gradient rule.
11. Added custom light-mode footer SVG (`assets/footer-light.svg`) paired via `<picture>`.
12. Replaced slow/unreliable third-party banner generators with zero-latency self-hosted repository SVGs.
13. Added explicit `viewBox`, `role="img"`, and `aria-label` accessibility attributes to all custom SVGs.
14. Used system font stacks (`Segoe UI`, `Cascadia Code`, `Consolas`) so SVG typography renders cleanly across Windows, macOS, and Linux.
15. Kept SVG markup lightweight (<4 KB per file) with clean XML formatting and LF line endings.

## B. Lemxy-Inspired Layout & Tech Stack Showcase (16–30)

16. Adopted centered `<h1>` hero headline styling inspired by `github.com/Lemxy` while tailoring copy to Alimul Avro.
17. Crafted concise two-line centered value proposition highlighting both native Windows systems and offline-first cross-platform apps.
18. Upgraded top badge strip to cohesive `for-the-badge` pills with accurate project counts (`11+ Flagship Projects`).
19. Added explicit `Systems: Rust · C++ · C#` badge to reflect recent Rust engineering focus.
20. Added explicit `Apps: Flutter · SQLite` badge with official Flutter logo.
21. Replaced legacy shields-only tech section with crisp 40px `skillicons.dev` icons matching Lemxy's visual rhythm.
22. Split tech icons into two balanced centered rows: Row 1 (Languages & Data) and Row 2 (Platforms & Tooling).
23. Added `Rust` icon to tech stack (previously missing from profile).
24. Added `C` icon to tech stack to reflect C/CS50 systems work.
25. Added `TypeScript`, `JavaScript`, `HTML`, and `CSS` icons to represent web labs and tools.
26. Added `Git`, `GitHub`, and `GitHub Actions` icons to highlight CI/CD discipline.
27. Added `VS Code`, `CMake`, and `PowerShell` icons to match actual Windows build & scripting workflows.
28. Standardized `12px` icon spacing between every `skillicons.dev` icon for balanced horizontal alignment.
29. Added descriptive `alt` attributes to every single tech icon for accessibility and screen readers.
30. Verified `skillicons.dev` HTTP 200 response live before publishing.

## C. Flagship Projects Showcase & Accuracy Fixes (31–52)

31. Fixed outdated "8 flagship apps" count to accurately showcase 11+ flagship projects plus upstream WinRust contributions.
32. Split projects into two dedicated tables: **Native Windows Systems, Telemetry & Shell Tools** and **Offline-First Apps for Windows & Android**.
33. Added **[ByteOn-WinRust](https://github.com/alimul-avro/ByteOn-WinRust)** with accurate v2.0.0 telemetry summary (8 pills, temps, watts, 29 palettes, native Win32 settings).
34. Added **[ByteOn-RS](https://github.com/alimul-avro/ByteOn-RS)** (`Rust` · `egui` · `wgpu`) with verified `v0.3.0` release link.
35. Added **[WinRust-FTP](https://github.com/alimul-avro/WinRust-FTP)** (`Rust`) with accurate `ftp://<ip>:3721` Windows Explorer workflow description.
36. Avoided broken `/releases/latest` 404 link on `WinRust-FTP` by linking directly to `Source`.
37. Added **WinRust (Upstream)** row highlighting merged open-source PRs (`#4361` mod store & `#4362` Dynamic Island mod widgets).
38. Updated **ByteOn** description to highlight `C++20` + `Direct2D` architecture and verified `v1.5.0` release tag.
39. Updated **AutoPad** row with `C#` · `ViGEm` · `WinForms` stack and verified `v1.0.1` release tag.
40. Updated **ARVION** row with exact `Flutter` · `Dart` · `SQLite` stack, EN/বাংলা support, and `v1.0.1` tag.
41. Updated **EDORA** row with verified `v1.0.1` release link and bilingual note.
42. Updated **FarmFelo** row to highlight poultry, livestock, veterinary logs, and encrypted SQLite (`v1.0.1`).
43. Updated **PASSNEST** row to highlight `Argon2id` + `AES-256-GCM`, Windows/Android/browser extension (`v1.0.1`).
44. Updated **Spendly** row to highlight exact integer accounting and EN/বাংলা support (`v1.0.1`).
45. Updated **Readora** row to highlight Liquid Glass PDF UI, multi-window support, and verified `v1.1.0` release tag.
46. Replaced generic "Latest release" column text with actual verified version tags (`v2.0.0`, `v1.5.0`, `v1.1.0`, `v1.0.1`, `v0.3.0`).
47. Added a dedicated `Stack` column with inline monospace tags for instant recruiter/developer scanning.
48. Added collapsible `<details>` section for **Interactive Physics Labs, Calculators & Web Utilities** to keep the main profile clean.
49. Linked all 4 science/physics repos (`Physics-sim-Lab`, `Electromagnetic-Wave-Simulation`, `simple-pendulum-sim`, `Periodic-Table-Explorer`).
50. Linked all 5 developer/calculator utilities (`avro-code-html-online-editor`, `prompt-splitter`, `Sci-Calculator`, `CGPA-Calculator`, `Unit-Converter`).
51. Linked all 3 study/focus apps (`Pomodoro-Timer`, `Flashcards-App`, `To-Do-List-App`).
52. Updated bottom CTA to accurately reflect `Explore all 28+ repositories →`.

## D. Live Analytics, Contribution Snake & Automation (53–70)

53. Added theme-aware `<picture>` GitHub Stats card (`tokyonight` in dark mode, `default` in light mode) via `github-readme-stats-fast.vercel.app`.
54. Enabled `show_icons=true`, `hide_border=true`, and `count_private=true` on the stats card.
55. Added theme-aware `<picture>` Top Languages compact card (`langs_count=8`) aligned side-by-side with the stats card at matching `170px` height.
56. Verified both `github-readme-stats-fast.vercel.app` endpoints return HTTP 200 live.
57. Added dark/light `<picture>` animated GitHub Contribution Grid Snake matching Lemxy's signature visual closer.
58. Created `.github/workflows/snake.yml` using `Platane/snk/svg-only@v3` to generate both light and dark snake SVGs.
59. Configured `snake.yml` with `crazy-max/ghaction-github-pages@v3.1.0` pushing cleanly to the `output` branch.
60. Configured `snake.yml` triggers for `push` to `main`, 12-hour `schedule` (`0 */12 * * *`), and manual `workflow_dispatch`.
61. Scoped `snake.yml` permissions to least-privilege `contents: write` with a 5-minute `timeout-minutes` safeguard.
62. Created `scripts/validate_profile.py` to statically verify SVG XML validity, `viewBox` presence, relative links, `<img>` `alt` attributes, and LF hygiene.
63. Created `.github/workflows/validate.yml` to run `scripts/validate_profile.py` automatically on every push and pull request.
64. Added `.gitattributes` enforcing consistent LF line endings across `.md`, `.svg`, `.yml`, and `.py` files.
65. Added `.gitignore` excluding Python cache and OS metadata artifacts.
66. Upgraded "How I build" bullet list into a structured **Engineering Principles** two-column table.
67. Highlighted local-first cryptography (`Argon2id` + `AES-256-GCM`) and zero-telemetry stance in Engineering Principles.
68. Highlighted native Rust/C++20/Direct2D/egui/wgpu performance engineering alongside Flutter/Dart cross-platform work.
69. Highlighted automated CI checks and reproducible GitHub Releases.
70. Documented all 100 improvements transparently in `docs/IMPROVEMENTS_100.md`.

## E. ByteOn-WinRust Project README & Documentation Upgrades (71–100)

71. Added centered header with shield badges (Release `v2.0.0`, WinRust Mod Store Merged, 8 Widgets, 29 Palettes, CI, MIT License) to `ByteOn-WinRust/README.md`.
72. Fixed outdated "6 selectable hardware pills" claim to accurately document all **8 selectable hardware pills** (CPU, RAM, GPU, VRAM, Motherboard, Whole System, Internet Speed, Battery).
73. Documented **Motherboard (`show_mobo`)** and **Whole System (`show_sys`)** pills with temperature (`°C`/`°F`) and power (`W`) readouts.
74. Documented **CPU & GPU temperature and power (W)** inline sensor options (`show_cpu_temp`, `show_cpu_power`, `show_gpu_temp`, `show_gpu_power`).
75. Fixed conflicting "7 built-in palettes" text to accurately reflect all **29 palettes** (`traffic` through `material`, `mono`, and `custom`).
76. Documented **smooth RGB gradient interpolation** (`color_smooth`) and custom CSV palette support (`custom_palette_csv`).
77. Documented **per-widget surface placement** (`cpu_place`..`battery_place`: `all`, `bar`, `mini`, `open`, `bar+mini`, `bar+open`, `island`).
78. Documented **trend arrows** (`↗`, `→`, `↘`) and configurable `trend_window` (`2–6`).
79. Documented **Eco mode on low battery** (`eco_on_battery`) to conserve laptop power automatically.
80. Documented **GPU/VRAM idle auto-hide** (`gpu_idle_hide`) and **Network idle auto-hide / zero-direction / download graph** (`net_hide_idle`, `net_show_zero`, `net_graph`, `net_min_unit`).
81. Documented all **5 search commands**: `ByteOn: stats`, `ByteOn: copy markdown`, `ByteOn: presets`, `ByteOn: reset net`, and `ByteOn: reset peaks`.
82. Documented **sustained high-load alert** (`sustained_warn_sec`), per-component GPU/VRAM warning thresholds (`gpu_warn_percent`, `vram_warn_percent`), and temperature/power warning thresholds (`temp_warn_c`, `power_warn_w`).
83. Documented **battery critical alert** (`battery_critical`) and **charge limit alert** (`charge_limit_alert`) alongside `battery_low` hysteresis.
84. Documented **network peak speed alert** (`net_peak_alert_mbps`) and **fixed per-stat colour overrides** (`cpu_tint`, `ram_tint`, `gpu_tint`, `vram_tint`).
85. Added dedicated **Quick Install & Presets** section documenting `scripts/install.ps1`, `scripts/uninstall.ps1`, and one-click presets.
86. Documented all three bundled INI presets: [`presets/gamer.ini`](https://github.com/alimul-avro/ByteOn-WinRust/blob/main/presets/gamer.ini), [`presets/laptop.ini`](https://github.com/alimul-avro/ByteOn-WinRust/blob/main/presets/laptop.ini), and [`presets/minimal.ini`](https://github.com/alimul-avro/ByteOn-WinRust/blob/main/presets/minimal.ini).
87. Added link to interactive HTML palette previewer (`docs/palette-preview.html`) alongside `docs/palettes.svg`.
88. Linked `docs/TROUBLESHOOTING.md`, `docs/SECURITY.md`, and `docs/CONTRIBUTING.md` in the quick-links table.
89. Updated the Comparison table to reflect 8 hardware pills (including Motherboard, System, Temps & Watts) and 5 search commands.
90. Updated the Repository Layout tree to include `presets/`, `scripts/install.ps1`, `scripts/uninstall.ps1`, `scripts/check_links.py`, `scripts/check_repo_hygiene.py`, `scripts/generate_palette_card.py`, `.github/workflows/release.yml`, and all new docs.
91. Grouped the Settings reference cleanly by category (Placement & Typography, Widgets & Sensors, Visual Style & Palettes, Alerts & Thresholds) for fast lookup.
92. Added upstream WinRust merged PR links (`#4361`, `#4362`) prominently in the header and overview.
93. Added explicit **Requirements** note (WinRust v0.9.1+ on Windows 10/11, `permissions: system`, zero background daemon).
94. Verified all relative Markdown links in `ByteOn-WinRust` pass `scripts/check_links.py`.
95. Verified LF line endings and no UTF-8 BOM across `ByteOn-WinRust` via `scripts/check_repo_hygiene.py`.
96. Verified `mods/byteon-stats.rhai` passes all static checks (`scripts/check_mod.py`).
97. Verified all 16 unit tests in `scripts/test_check_mod.py` pass cleanly.
98. Verified `alimul-avro/alimul-avro` passes `scripts/validate_profile.py` with zero errors.
99. Committed and pushed `alimul-avro/alimul-avro` to GitHub `main` (triggering both `snake.yml` and `validate.yml` workflows live).
100. Committed and pushed `ByteOn-WinRust` README updates cleanly to GitHub `main` so both profile and flagship project stay in sync.
