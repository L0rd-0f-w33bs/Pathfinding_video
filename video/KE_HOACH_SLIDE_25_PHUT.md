# Kế hoạch slide — video Pathfinding 23:25

> **Mục đích:** hướng dẫn nội dung từng slide để nhóm tự dựng slide, không phải file slide hoàn chỉnh.  
> **Nguồn thời gian:** kịch bản `LOI_THOAI_25_PHUT.md` — tổng **23:25**, trần **25:00**.  
> **Số slide:** **33** (32 slide theo kế hoạch + 1 slide cảm ơn theo mẫu thiết kế). Mỗi slide một ý; phần lớn 3–5 bullet; slide animation là một clip 16:9.

## Quy ước thiết kế

- **Figure:** dùng bản vector SVG/PDF từ `Pathfinding_report/figures/`; không chụp màn hình. Caption ghi nguồn và phạm vi (main run / JPS run / TUNE / một seed).
- **Số liệu:** chỉ dùng số đã chốt trong báo cáo; trên slide ghi rõ “scenario 0” hoặc “median 70 scenario”.

## Tổng quan 33 slide

| # | Thời gian | Người | Slide | Visual chính |
|---:|---|---|---|---|
| 01 | 0:00–0:15 | Sơn | Tiêu đề, nhóm, đề tài | map background |
| 02 | 0:15–0:40 | Sơn | Hook: cùng bản đồ, bốn cách tìm đường | 4 thumbnail |
| 03 | 0:40–1:25 | Sơn | Bài toán, movement model, no-corner-cutting | sơ đồ lưới |
| 04 | 1:25–2:15 | Sơn | Benchmark, metric, protocol | 2 map + bảng |
| 05 | 2:15–2:50 | Sơn | A\*: `f = g + h`, open/closed | map + formula |
| 06 | 2:50–3:15 | Sơn | Octile heuristic, tie-break | sơ đồ dx/dy |
| 07 | 3:15–3:25 | Sơn | **Animation A\*** | `clips/astar.mp4` |
| 08 | 3:25–4:40 | Sơn | Chứng minh admissible/consistent; complexity | triangle + bảng |
| 09 | 4:40–5:35 | Sơn | Kết quả A\* | big numbers + map |
| 10 | 5:35–6:40 | Sơn | Kết luận phần A\* | map crop |
| 11 | 6:40–7:30 | Minh | Theta\*: any-angle, PATH1/PATH2 | `theta_vs_astar_final.png` |
| 12 | 7:30–8:45 | Minh | Supercover LOS + phản ví dụ 3×3 | `theta_los_3x3.png` |
| 13 | 8:45–8:59 | Minh | **Animation Theta\* vs A\*** | `clips/theta.mp4` |
| 14 | 8:59–9:45 | Minh | Kết quả Theta\*: lợi ích và cái giá | metric cards + map |
| 15 | 9:45–10:35 | Minh | Complexity, validation, phạm vi | formula + code |
| 16 | 10:35–11:53 | Minh | Kết luận phần Theta\* | map/3×3 |
| 17 | 11:53–12:35 | Triết | JPS: symmetry pruning, natural/forced | sơ đồ 5×5 |
| 18 | 12:35–13:10 | Triết | Jump point, proof sketch, complexity | `jps_final.png` |
| 19 | 13:10–13:22 | Triết | **Animation A\* vs JPS** | `clips/jps.mp4` |
| 20 | 13:22–14:20 | Triết | Kết quả JPS 70 scenario | `jps_scaling.svg` |
| 21 | 14:20–15:40 | Triết | Ablation: cache + density scaling | `density_scaling.svg` |
| 22 | 15:40–17:03 | Triết | Kết luận phần JPS | `jps_final.png` |
| 23 | 17:03–17:50 | Tuấn | ACO: pheromone, xác suất, cycle | sơ đồ ant |
| 24 | 17:50–18:30 | Tuấn | ACO naive, complexity, ý nghĩa hội tụ | blank/bảng |
| 25 | 18:30–19:10 | Tuấn | Informed ACO, excess-cost, Dijkstra potential | formula |
| 26 | 19:10–19:22 | Tuấn | **Animation informed ACO** | `clips/aco.mp4` |
| 27 | 19:22–20:10 | Tuấn | Kết quả naive vs informed | `aco_quality.svg` |
| 28 | 20:10–20:45 | Tuấn | Tuning β | `aco_beta_sweep.svg` |
| 29 | 20:45–21:30 | Tuấn | Hội tụ + peak memory | `aco_convergence.svg` + `peak_memory.svg` |
| 30 | 21:30–22:31 | Tuấn | Kết luận phần ACO | `aco_final.png` |
| 31 | 22:31–22:55 | Minh | Tổng hợp 4 thuật toán | `main_runtime_expanded.svg` |
| 32 | 22:55–23:15 | Minh | Giới hạn & hướng phát triển | 2 card |
| 33 | 23:15–23:25 | Minh | Cảm ơn | wireframe |

---

## Chi tiết từng slide

### Slide 01 — Tiêu đề (0:00–0:15 · Sơn)

**Mục tiêu:** giới thiệu nhóm, đề tài, 4 thuật toán.

**Bullets:** không dùng bullet; chỉ title/subtitle.

- Title: **Pathfinding trên lưới — Heuristic Search vs Metaheuristics**
- Subtitle: *Chủ đề 4 · Giải thuật Nâng cao (CO5115)*
- Nhóm: Trương Minh Sơn · Lê Quang Minh · Trần Minh Triết · Nguyễn Hoàng Quốc Tuấn
- GVHD: Lê Hồng Trang

**Visual:** nền map crop từ `stills/astar_final.png` (phần map, làm tối 40%), logo trường góc trên; 4 chip `A*`, `Theta*`, `JPS`, `ACO`.

**Cue:** mở đầu bằng lời chào; lower-third **Trương Minh Sơn — A\***.

---

### Slide 02 — Hook (0:15–0:40 · Sơn)

**Mục tiêu:** treo câu hỏi trung tâm.

**Bullets:**

- Cùng một bản đồ · 70 scenario · 4 thuật toán.
- **Cái gì tối ưu? Cái gì nhanh? Cái gì thực sự dùng được?**
- Animation và số liệu được sinh từ code thật.

**Visual:** 4 thumbnail map nhỏ (cắt phần map của `stills/astar_final.png`, `theta_vs_astar_final.png`, `jps_final.png`, `aco_final.png`). Có thể dùng `contact_sheet.png` nếu muốn 2×2.

**Cue:** không đọc số; nhấn mạnh câu hỏi.

---

### Slide 03 — Bài toán (0:40–1:25 · Sơn)

**Mục tiêu:** phát biểu formal và quy ước benchmark.

**Bullets:**

- Lưới 8-connected: free/obstacle, start, goal.
- Ngang/dọc cost `1`; chéo cost `√2`; **không cắt góc**.
- Path hợp lệ; tối thiểu hóa tổng cost.
- `Theta*` any-angle; `ACO` stochastic — cùng đề bài, khác “hợp đồng”.

**Visual:** sơ đồ 4×4 hoặc 5×5: 8 hướng, một bước chéo hợp lệ và một bước chéo bị chặn vì cắt góc; highlight start/goal.

**Ghi chú:** no-corner-cutting là một phần của benchmark, không phải lựa chọn implementation.

---

### Slide 04 — Benchmark & metric (1:25–2:15 · Sơn)

**Mục tiêu:** dữ liệu, protocol, độ tin cậy.

**Bullets:**

- MovingAI: 7 map 512×512 (4 room, 3 maze); 70 scenario (10/map).
- A\*/Theta\*/JPS: 1 run/scenario; ACO: 30 seed, budget 500 ms.
- Metric: cost, gap vs A\*, runtime, expanded/evaluations, success, memory.
- Median + IQR; 145 test; A\*/JPS khớp optimum 70/70.

**Visual:** 2 thumbnail map (một room, một maze); bảng nhỏ `room 4 · maze 3`; 4 icon metric.

**Cue:** chỉ vào bảng khi nói “70 scenario”; nhấn mạnh A\*/JPS là reference.

---

### Slide 05 — A\*: ý tưởng (2:15–2:50 · Sơn)

**Mục tiêu:** vào thuật toán A\* và công thức `f = g + h`.

**Bullets:**

- `f(n) = g(n) + h(n)`.
- `g`: cost từ start; `h`: ước lượng tới goal.
- Open list = min-heap; closed set; lazy deletion.
- Tie-break: `h` nhỏ hơn khi `f` bằng nhau.

**Visual:** formula lớn bên trái; map crop từ `stills/astar_final.png` bên phải; một đường path mờ.

**Cue:** title card nhỏ **Trương Minh Sơn — A\***.

---

### Slide 06 — Octile & movement model (2:50–3:15 · Sơn)

**Mục tiêu:** heuristic và tie-break.

**Bullets:**

- `h = max(dx,dy) + (√2−1)·min(dx,dy)`.
- Là cost rẻ nhất trên lưới không obstacle.
- Tie-break theo `h`: giảm expanded, không đổi optimality.
- Cùng 8 hướng; không cắt góc.

**Visual:** lưới nhỏ với `dx`, `dy`, một đường chéo và đường ngang; công thức octile.

**Cue:** ngay trước animation; nói “bây giờ xem A\* chạy”.

---

### Slide 07 — Animation A\* (3:15–3:25 · Sơn)

**Mục tiêu:** demo trực quan.

**Visual:** toàn màn hình `clips/astar.mp4` (10 giây); giữ frame cuối.

**Caption/bullet nhỏ:**

- Xanh = đã mở rộng; vàng = frontier; đỏ = path.
- `16room_000[0]` · full-map 512×512 · viewport 88×88.

**Cue:** bật clip tại **3:15**; nhắc “số expanded là của toàn bản đồ”.

---

### Slide 08 — A\*: proof & complexity (3:25–4:40 · Sơn)

**Mục tiêu:** giải thích vì sao A\* tối ưu.

**Bullets:**

- **Admissible:** octile ≤ chi phí thật.
- **Consistent:** `|h(u)−h(v)| ≤ c(u,v)`.
- Hệ quả: node pop có `g` cuối; mỗi node expanded ≤ 1 lần; goal pop đầu tiên là tối ưu.
- `O(|E| log |V|)` thời gian; `O(|V|)` bộ nhớ.

**Visual:** sơ đồ tam giác `u—v` minh họa triangle inequality; bảng nhỏ “time/memory/data structures”.

**Note:** chỉ trình bày ý chính, không đọc toàn bộ chứng minh.

---

### Slide 09 — A\*: results (4:40–5:35 · Sơn)

**Mục tiêu:** kết quả kiểm chứng.

**Bullets:**

- 70/70 scenario khớp `optimal_distance` MovingAI.
- Scenario 0: **1.093** expanded · cost **92,01**.
- Là baseline để tính optimality gap.
- A\*/JPS gap 0; Theta\* có thể gap âm.

**Visual:** `stills/astar_final.png` (cắt map) + 2 big-number cards `70/70` và `1.093`.

**Cue:** không nói A\* nhanh nhất; nói “A\* là baseline chắc chắn”.

---

### Slide 10 — Kết luận phần A\* (5:35–6:40 · Sơn)

**Mục tiêu:** chốt phần A\* và chuyển ý.

**Bullets:**

- Tối ưu, dễ cài, dễ diễn giải; reference gap.
- Đơn giản, tổng quát; expanded nhiều hơn JPS.
- Chọn A\* khi cần giải chắc chắn, dễ kiểm chứng.
- **Tiếp theo:** nếu cho phép any-angle?

**Visual:** map crop từ `stills/astar_final.png`; một câu hỏi lớn “Any-angle?” ở góc.

**Cue:** giới thiệu Minh và `Theta*`.

---

### Slide 11 — Theta\*: any-angle (6:40–7:30 · Minh)

**Mục tiêu:** mở phần Theta\* và giải thích PATH1/PATH2.

**Bullets:**

- Waypoint có thể nối bằng đoạn thẳng nếu có LOS.
- **PATH 1:** bước lưới `s → s'`.
- **PATH 2:** shortcut `parent(s) → s'` nếu LOS.
- Heuristic Euclidean; không nhận octile override.

**Visual:** `stills/theta_vs_astar_final.png` (map A\* bên trái, Theta\* bên phải). Highlight đoạn any-angle.

**Cue:** title card **Lê Quang Minh — Theta\* & LOS**; lower-third.

---

### Slide 12 — Supercover LOS (7:30–8:45 · Minh)

**Mục tiêu:** quy tắc LOS và phản ví dụ.

**Bullets:**

- Hai endpoint free; mọi ô đoạn thẳng đi qua/chạm phải free.
- Chạm góc obstacle → LOS **false**.
- Đi qua giao điểm 4 ô free → hợp lệ.
- 3×3: đoạn `√2` bị loại; đường hợp lệ cost `2,0` — **không phải bug**.

**Visual:** `stills/theta_los_3x3.png` (hoặc `Pathfinding_report/figures/theta_counterexample.svg`); vẽ vòng đỏ tại góc obstacle.

**Note:** nếu từ chối mọi góc, mọi bước chéo bị loại; Theta\* mất any-angle.

---

### Slide 13 — Animation Theta\* (8:45–8:59 · Minh)

**Mục tiêu:** demo.

**Visual:** toàn màn hình `clips/theta.mp4` (14 giây); 7 giây đầu là A\*/Theta\*, 5 giây sau là 3×3.

**Caption:**

- A\*: 1.093 expanded · cost 92,01.
- Theta\*: 1.208 expanded · cost 87,97 · 4.608 LOS calls.

**Cue:** bật tại **8:45**; nói “đây là minh họa một scenario, không phải median”.

---

### Slide 14 — Theta\*: lợi ích và cái giá (8:59–9:45 · Minh)

**Mục tiêu:** kết quả định lượng.

**Bullets:**

- Path ngắn hơn A\* trong **60/70** scenario.
- Median gap **−4,53%**; không so cùng search space.
- Runtime chậm **4,4–5,5×**; expanded gần A\*.
- LOS cost + không có global optimality guarantee.

**Visual:** 4 metric cards; map crop từ `stills/theta_vs_astar_final.png`.

**Note:** gap âm không có nghĩa Theta\* “tốt hơn” A\* trên grid.

---

### Slide 15 — Theta\*: complexity & validation (9:45–10:35 · Minh)

**Mục tiêu:** độ phức tạp và độ tin cậy.

**Bullets:**

- `O(|V| log |V| + |V|·L)` time; `O(|V|)` memory.
- LOS check chi phối runtime.
- Validator kiểm tra từng segment; test LOS xuyên obstacle/chạm góc/4 ô free.
- Euclidean admissible; không dùng octile.

**Visual:** formula + đoạn code ngắn (3–5 dòng) từ `update_vertex`/LOS; hoặc sơ đồ luồng.

**Cue:** nói “validation nằm trong test suite”.

---

### Slide 16 — Kết luận phần Theta\* (10:35–11:53 · Minh)

**Mục tiêu:** chốt và chuyển sang JPS.

**Bullets:**

- Any-angle ngắn hơn ~4,5% median.
- Trả giá bằng LOS cost; không global optimality.
- Supercover LOS quyết định tính hợp lệ.
- Phù hợp path mượt; không phù hợp tối ưu lưới chặt.

**Visual:** 3×3 nhỏ hoặc map Theta\*; câu hỏi “nếu vẫn giữ path lưới tối ưu?”.

**Cue:** mời Triết.

---

### Slide 17 — JPS: pruning (11:53–12:35 · Triết)

**Mục tiêu:** giải thích symmetry pruning.

**Bullets:**

- Nhiều thứ tự bước cho cùng path → JPS loại bỏ.
- Natural neighbor; forced neighbor.
- Prune các neighbor còn lại.
- Bước chéo không có forced neighbor theo no-corner-cutting.

**Visual:** sơ đồ 5×5 với hướng đến từ trái; đánh dấu natural (xanh) và forced (cam); mũi tên bị prune (xám).

**Cue:** title card **Trần Minh Triết — JPS**.

---

### Slide 18 — Jump point, proof sketch, complexity (12:35–13:10 · Triết)

**Mục tiêu:** định nghĩa jump point và lý do JPS tối ưu.

**Bullets:**

- Jump point: goal, forced neighbor, hoặc diagonal có sub-jump.
- Canonical optimal path → mọi turn là jump point.
- `O(|V_J| log|V_J| + C_scan)`; worst case = A\*.
- Thiếu forced diagonal → mất tối ưu (test 3×3).

**Visual:** `stills/jps_final.png` với các tia jump; bên cạnh một sơ đồ nhỏ “canonical path”.

**Cue:** nhắc “JPS là A\* trên graph đã nén”.

---

### Slide 19 — Animation A\* vs JPS (13:10–13:22 · Triết)

**Mục tiêu:** demo.

**Visual:** `clips/jps.mp4` (12 giây).

**Caption:**

- A\*: 1.093 expanded; JPS: 35 expanded.
- 15 jump point · 2.979 cell scanned.
- Minh họa theo số node, không phải wall-clock.

**Cue:** bật tại **13:10**.

---

### Slide 20 — JPS: kết quả 70 scenario (13:22–14:20 · Triết)

**Mục tiêu:** kết quả chính.

**Bullets:**

- Median expanded: **514,5** vs **51.902,5** của A\*.
- Runtime: **39,8 ms** vs **604,3 ms**.
- Median speedup **16,63×**; A\*/JPS khớp 70/70.
- Scenario 0: 35 vs 1.093; lợi thế phụ thuộc map.

**Visual:** `Pathfinding_report/figures/jps_scaling.svg`; thêm 2 big-number cards.

**Note:** ghi rõ “JPS-focused run”; không trộn với main run.

---

### Slide 21 — JPS: cache & density (14:20–15:40 · Triết)

**Mục tiêu:** ablation và cảnh báo diễn giải.

**Bullets:**

- Jump cache: scanned cell giảm ~9,8% room; runtime tăng; p=1,55e-9; mặc định tắt.
- Density 5–30%: càng dày càng mở rộng nhiều.
- Density 40%: percolation làm instance dễ hơn.
- Bài học: đo trên implementation; đọc runtime cùng path length.

**Visual:** `Pathfinding_report/figures/density_scaling.svg` + bảng nhỏ cache (trước/sau).

**Cue:** đây là hai thí nghiệm, không phải kết quả chính.

---

### Slide 22 — Kết luận phần JPS (15:40–17:03 · Triết)

**Mục tiêu:** chốt và chuyển sang ACO.

**Bullets:**

- Nhanh nhất trên benchmark: 35 vs 1.093; 70 scenario lợi thế lớn.
- Phụ thuộc cấu trúc map; worst case vẫn A\*.
- Cache không giúp Python; implementation-specific.
- Luôn đo theo map family.

**Visual:** `stills/jps_final.png`.

**Cue:** mời Tuấn.

---

### Slide 23 — ACO: ý tưởng (17:03–17:50 · Tuấn)

**Mục tiêu:** giới thiệu ACO.

**Bullets:**

- Ant chọn neighbor theo `τ^α · η^β`.
- Cycle prevention; dead end → fail.
- Bay hơi; deposit best-so-far.
- Pheromone thưa + lazy evaporation.

**Visual:** sơ đồ ant trail/pheromone trên lưới; mũi tên xác suất; một đoạn map crop.

**Cue:** title card **Nguyễn Hoàng Quốc Tuấn — ACO**.

---

### Slide 24 — ACO naive, complexity, hội tụ (17:50–18:30 · Tuấn)

**Mục tiêu:** vì sao naive khó, chi phí mỗi vòng, ý nghĩa hội tụ.

**Bullets:**

- `η = 1/(1+d)`: `d` hàng trăm → weight gần phẳng.
- `O(n_ants·L)` mỗi vòng; không có expanded, dùng evaluations.
- “Hội tụ” = best-so-far giảm theo vòng; median/IQR nhiều seed.
- Không chứng minh global optimum.

**Visual:** formula + một vòng lặp rút gọn (4 dòng); không cần figure.

**Note:** nhấn mạnh “budget hữu hạn”.

---

### Slide 25 — Informed ACO (18:30–19:10 · Tuấn)

**Mục tiêu:** excess-cost potential và phân biệt hybrid.

**Bullets:**

- `η = 1/(1 + c(u,v) + h(v) − h(u))`.
- Potential: octile hoặc Dijkstra cost-to-go.
- Dijkstra preprocessing ngoài timer; ~2 MiB.
- Informed = hybrid A\*–ACO, không phải ACO thuần.

**Visual:** formula lớn; sơ đồ map/path nhỏ; nhãn “hybrid”.

**Cue:** nhắc “clip sau dùng β=2,5, một seed”.

---

### Slide 26 — Animation informed ACO (19:10–19:22 · Tuấn)

**Mục tiêu:** demo.

**Visual:** `clips/aco.mp4` (12 giây).

**Caption:**

- Informed Dijkstra · β=2,5 · seed 0 · 13 vòng.
- Cost 113,57 → 94,01; A\* 92,01; gap 2,17%.
- Naive ACO trên scenario: 0/10 run.

**Cue:** bật tại **19:10**; nói “một seed, không phải median”.

---

### Slide 27 — Kết quả naive vs informed (19:22–20:10 · Tuấn)

**Mục tiêu:** kết quả ACO chính.

**Bullets:**

- Naive: **30/2.100 = 1,4%** success; 0% maze.
- Informed Dijkstra β=8: **98,6%** success.
- Room 100%, maze 96,7%; median gap **0,24%**.
- Informed octile kém: 31,9% room; 3,3% maze.

**Visual:** `Pathfinding_report/figures/aco_quality.svg`.

**Note:** informed là hybrid; β=8 là cấu hình chính thức.

---

### Slide 28 — Tuning β (20:10–20:45 · Tuấn)

**Mục tiêu:** tham số quan trọng nhất.

**Bullets:**

- β=1: 31,7% success; gap 0,847.
- β=8: 100% success; gap 0,0005.
- α, ρ, `n_ants` thay đổi ít hơn nhiều.

**Visual:** `Pathfinding_report/figures/aco_beta_sweep.svg`.

**Note:** sweep trên TUNE; không phải final test.

---

### Slide 29 — Hội tụ & peak memory (20:45–21:30 · Tuấn)

**Mục tiêu:** minh họa hội tụ và chi phí bộ nhớ.

**Bullets:**

- Convergence: median best-so-far ± IQR, 10 seed; naive 0/10.
- Một seed tốt không chứng minh optimum.
- Informed Dijkstra thêm ~2 MiB.
- Baseline ~19 MiB; deterministic gần 0,2 MiB.

**Visual:** 2 panel: `aco_convergence.svg` (trái) + `peak_memory.svg` (phải).

**Note:** không đọc từng con số trên trục; chỉ nhấn xu hướng.

---

### Slide 30 — Kết luận phần ACO (21:30–22:31 · Tuấn)

**Mục tiêu:** chốt ACO và chuyển sang kết luận tổng quát.

**Bullets:**

- Pure ACO không cạnh tranh; informed chỉ mạnh với potential.
- Heuristic information + budget quyết định.
- NFL: kết luận theo bài toán/metric.
- Informed là hybrid, không phải pure ACO.

**Visual:** `stills/aco_final.png` (map crop + chart nhỏ).

**Cue:** mời Minh chốt.

---

### Slide 31 — Tổng hợp 4 thuật toán (22:31–22:55 · Minh)

**Mục tiêu:** bức tranh tổng quát.

**Bullets:**

- A\*/JPS: tối ưu grid; JPS nhanh hơn nhưng geometry-dependent.
- Theta\*: any-angle ngắn hơn, trả giá LOS, không global optimality.
- ACO: pure yếu; informed hybrid, cần potential mạnh.
- Đo bằng cost, gap, runtime, expanded/evaluations, success, memory.

**Visual:** `Pathfinding_report/figures/main_runtime_expanded.svg` (A\*, Theta\*, JPS) + callout nhỏ: “ACO: informed β=8 — 98,6% success, gap 0,24%”. Ghi rõ “hình không gồm ACO”.

**Cue:** title card **Lê Quang Minh — Kết luận tổng quát**.

---

### Slide 32 — Giới hạn & hướng phát triển (22:55–23:15 · Minh)

**Mục tiêu:** kết thúc.

**Bullets:**

- Giới hạn: 10 scenario/map; một máy; Python; ACO budget 500 ms.
- Chưa làm 3D SPSO; Theta\* chỉ 10 seed cho convergence.
- Hướng: GA/PSO, benchmark lớn hơn, code biên dịch, exact any-angle, potential tốt hơn.
**Visual:** hai card trắng: “Giới hạn” và “Hướng phát triển”.

**Cue:** giữ slide khi nói phần limitations/future work.

---

### Slide 33 — Cảm ơn (23:15–23:25 · Minh)

**Mục tiêu:** kết thúc video theo đúng mẫu thiết kế.

**Text:** **Cảm ơn!** / “Thầy/cô và các bạn đã theo dõi.”

**Visual:** nền trắng, motif wireframe ở góc (như slide cuối của mẫu), dòng nhỏ `Pathfinding · CO5115`.

**Cue:** giữ slide này đến hết video; lower-third **Lê Quang Minh — Kết luận tổng quát**.

---

## Ghi chú chèn animation

| Clip | File | Cue | Thời lượng |
|---|---|---:|---:|
| A\* | `clips/astar.mp4` | 3:15 | 10 s |
| Theta\* vs A\* | `clips/theta.mp4` | 8:45 | 14 s |
| A\* vs JPS | `clips/jps.mp4` | 13:10 | 12 s |
| Informed ACO | `clips/aco.mp4` | 19:10 | 12 s |

- Chèn full-bleed, auto-play; clip không có audio.
- Sau khi clip hết, **giữ frame cuối** đến khi người nói chuyển slide.
- Không chồng lower-third lên số liệu/counter của animation; đặt lower-third ở đáy hoặc che bằng thanh mờ.

## Mapping hình ảnh

- Animation: `clips/astar.mp4`, `clips/theta.mp4`, `clips/jps.mp4`, `clips/aco.mp4`.
- Still: `stills/astar_final.png`, `stills/theta_vs_astar_final.png`, `stills/theta_los_3x3.png`, `stills/jps_final.png`, `stills/aco_final.png`.
- Figure báo cáo: `Pathfinding_report/figures/theta_counterexample.svg`, `main_runtime_expanded.svg`, `aco_quality.svg`, `aco_beta_sweep.svg`, `aco_convergence.svg`, `jps_scaling.svg`, `density_scaling.svg`, `peak_memory.svg`.
- Nên dùng SVG/PDF vector; nếu slide cần PNG thì xuất từ SVG ở kích thước cao (≥ 2×).

## Checklist trước khi xuất video

- [ ] Có tên người trình bày trên mọi slide (lower-third).
- [ ] Slide animation đúng cue; clip chạy hết, giữ frame cuối.
- [ ] Không có slide nào quá 5 bullet, body < 20 pt.
- [ ] Caption figure ghi rõ nguồn và phạm vi số liệu.
- [ ] Phân biệt ACO naive vs informed; Theta\* không tối ưu any-angle.
- [ ] Không trộn main run và JPS run khi nói runtime.
- [ ] Tổng thời lượng vẫn 23:25, dưới trần 25:00.
