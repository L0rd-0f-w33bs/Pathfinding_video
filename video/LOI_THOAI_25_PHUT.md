# Lời thoại thuyết trình chi tiết theo từng slide (40 slide — ~23:25)

| Phần | Slide | Thời gian | Người trình bày |
| :--- | :--- | :--- | :--- |
| Mở đầu | Slide 01–06 | 0:00–2:15 | Trương Minh Sơn |
| Phần 02: A\* | Slide 07–13 | 2:15–6:40 | Trương Minh Sơn |
| Phần 03: Theta\* & LOS | Slide 14–20 | 6:40–11:53 | Lê Quang Minh |
| Phần 04: JPS | Slide 21–27 | 11:53–17:03 | Trần Minh Triết |
| Phần 05: ACO | Slide 28–36 | 17:03–22:31 | Nguyễn Hoàng Quốc Tuấn |
| Phần 06: Kết luận | Slide 37–40 | 22:31–23:25 | Lê Quang Minh |

> Ghi chú: các dòng `[CUE ...]` là hướng dẫn chuyển slide / bật clip, không đọc.
> Bản tách theo từng thành viên nằm trong `video/loi_thoai/`.

---

## Phần mở đầu (0:00–2:15)

### Slide 01 — Tìm đường trên lưới ở quy mô lớn *(0:00–0:15)*
**[Title slide — Giới thiệu nhóm và đề tài]**

Xin chào thầy/cô và các bạn. Mình là Trương Minh Sơn, đại diện nhóm bốn thành viên phụ trách phần mở đầu và thuật toán A\*. Hôm nay nhóm mình trình bày Chủ đề 4: so sánh metaheuristics với heuristic search trên bài toán tìm đường trên lưới ở quy mô lớn, với bốn thuật toán là A\*, Theta\*, JPS và ACO.

### Slide 02 — Mục Lục *(0:15–0:25)*
Bài trình bày gồm sáu phần: đầu tiên là đặt vấn đề và benchmark, tiếp theo lần lượt là A\*, Theta\* kèm supercover LOS, JPS, ACO và biến thể informed ACO, cuối cùng là phần kết luận tổng quát cùng hướng phát triển.

### Slide 03 — Phần 01: Đặt vấn đề *(0:25–0:30)*
*(Chuyển sang Phần 01 — Đặt vấn đề.)*

### Slide 04 — Cùng một bản đồ, bốn cách tìm đường *(0:30–0:50)*
Trước khi đi vào chi tiết, mời thầy/cô và các bạn nhìn cùng một bản đồ nhưng được giải bằng bốn cách khác nhau: A\*, Theta\*, JPS và ACO. Câu hỏi xuyên suốt bài trình bày của nhóm là: phương pháp nào tối ưu, phương pháp nào nhanh, và phương pháp nào thực sự khả thi ở quy mô lớn?

### Slide 05 — Bài toán tìm đường trên lưới *(0:50–1:30)*
Bài toán được phát biểu trên một lưới 8-connected, mỗi ô là free cell hoặc obstacle, với điểm start và goal đều là free cell. Bước ngang/dọc có chi phí 1, bước chéo có chi phí √2, và áp dụng quy tắc **no-corner-cutting** nghiêm ngặt: một bước chéo chỉ hợp lệ khi cả ô đích lẫn hai ô kề cạnh đều trống. Đây là một phần định nghĩa của benchmark chứ không phải lựa chọn cài đặt.

Mục tiêu là tìm một path hợp lệ có tổng cost nhỏ nhất. Lưu ý rằng Theta\* mở rộng sang không gian any-angle nên có thể nối thẳng hai waypoint nếu có line of sight, còn ACO là thuật toán stochastic nên cần đánh giá qua nhiều seed.

### Slide 06 — Benchmark & metric *(1:30–2:15)*
Nhóm sử dụng bộ dữ liệu MovingAI gồm 7 bản đồ kích thước 512×512 thuộc hai map family (4 room và 3 maze), mỗi bản đồ lấy mẫu 10 scenario — tổng cộng 70 scenario TEST. Các thuật toán deterministic (A\*, Theta\*, JPS) chạy 1 lần mỗi scenario; ACO chạy 30 seed độc lập với time budget 500 ms.

Nhóm báo cáo sáu nhóm metric: cost và optimality gap so với A\*, runtime, expanded node hoặc evaluations, success rate và peak memory; tóm tắt bằng median và IQR kèm kiểm định paired. Toàn bộ mã nguồn viết bằng Python thuần (standard library), được kiểm chứng bằng 145 unit test, và cả A\* lẫn JPS đều khớp đúng reference optimum trên 70/70 scenario.

---

## Phần 02: A\* (2:15–6:40)

### Slide 07 — Phần 02: A\* *(2:15–2:20)*
*(Chuyển sang Phần 02 — A\*.)*

### Slide 08 — A\* — tối ưu bằng ước lượng *(2:20–2:50)*
Mình bắt đầu với A\* — nền tảng của các phương pháp heuristic search. Với mỗi node `n`, thuật toán lưu `g(n)` là chi phí tốt nhất đã biết từ start, `h(n)` là ước lượng chi phí còn lại tới goal, và ưu tiên mở rộng theo `f(n) = g(n) + h(n)`.

Open list là một min-heap đi kèm closed set và kỹ thuật lazy deletion: khi tìm được đường tốt hơn tới một node, phần tử cũ trên heap không bị xóa ngay mà sẽ bị bỏ qua khi pop ra. Tie-break ưu tiên `h` nhỏ hơn khi `f` bằng nhau để thu hẹp vùng khám phá mà không làm mất tính tối ưu.

### Slide 09 — Octile heuristic & tie-break *(2:50–3:15)*
Trên lưới 8-connected, heuristic tự nhiên nhất là **octile distance**: `h(n) = max(dx, dy) + (√2 − 1) · min(dx, dy)`. Đây chính là chi phí rẻ nhất để đi hết độ lệch `(dx, dy)` trên lưới không có obstacle; vì vậy khi có obstacle, chi phí thực tế chỉ có thể bằng hoặc lớn hơn.

### Slide 10 — Animation: A\* (`astar.mp4`) *(3:15–3:25)*
**[CUE 3:15 — bật `astar.mp4`, dài 10 giây; giữ frame cuối khi hết clip.]**

Trong clip minh họa vùng 88×88 của `16room_000` scenario 0, các ô xanh là node đã expanded, các ô vàng là frontier chờ trên open list, và đường đỏ là optimal path xuất hiện khi A\* pop goal. Lưu ý rằng con số expanded hiển thị là tính trên toàn bộ bản đồ 512×512 chứ không chỉ riêng vùng nhỏ này.

### Slide 11 — Vì sao A\* tối ưu? *(3:25–4:40)*
Có ba tính chất đảm bảo tính đúng của A\*. Thứ nhất, octile heuristic là **admissible**: `h_octile(n) ≤ h*(n)`, không bao giờ ước lượng quá chi phí thật. Thứ hai, octile là **consistent**: với mọi cạnh hợp lệ `(u, v)`, `|h(u) − h(v)| ≤ c(u, v)`. Nhờ đó, mỗi khi một node được pop khỏi open list thì giá trị `g` của nó đã là cuối cùng, và mỗi node chỉ bị expanded tối đa một lần — đây cũng là lý do closed set luôn an toàn. Thứ ba, tại lần đầu goal được pop, A\* đảm bảo trả về optimal path.

Về độ phức tạp, với binary heap, A\* tốn `O(|E| log |V|)` thời gian và `O(|V|)` bộ nhớ. Trong Python, chi phí thực tế chủ yếu đến từ thao tác heap và hash table khi open list có kích thước lớn.

### Slide 12 — A\* — baseline tối ưu *(4:40–5:35)*
Nhìn vào kết quả trên toàn bộ 70 scenario TEST: A\* khớp chính xác cột `optimal_distance` của MovingAI trên cả **70/70** scenario với optimality gap đúng bằng **0**. Median expanded node là **51.902,5** và median runtime là **576,4 ms** trong main benchmark (Python thuần). Riêng trên `16room_000[0]` trong clip vừa rồi, A\* mở rộng 1.093 node và trả về cost 92,01.

### Slide 13 — Kết luận phần A\* *(5:35–6:40)*
Tóm lại, A\* là baseline chuẩn: tối ưu, tổng quát, dễ cài đặt và làm mốc để tính optimality gap cho cả Theta\*, JPS lẫn ACO. Dù mở rộng nhiều node hơn JPS, A\* vẫn là lựa chọn tự nhiên khi ta cần sự đảm bảo tối ưu tuyệt đối và mã nguồn dễ kiểm chứng.

Câu hỏi tiếp theo là: nếu nới lỏng ràng buộc lưới để đi thẳng theo góc bất kỳ (**any-angle**) thì kết quả sẽ thay đổi ra sao? Mời bạn Lê Quang Minh trình bày phần Theta\* và LOS.

---

## Phần 03: Theta\* và line of sight (6:40–11:53)

### Slide 14 — Phần 03: Theta\* & LOS *(6:40–6:45)*
*(Chuyển sang Phần 03 — Theta\* & LOS.)*

### Slide 15 — Theta\* — any-angle path *(6:45–7:30)*
Mình là Lê Quang Minh, phụ trách phần Theta\* và LOS. Theta\* mở rộng A\* bằng ý tưởng any-angle: nếu `parent(s)` nhìn thẳng tới neighbour `s'` mà không vướng obstacle, thuật toán có thể nối tắt thẳng `parent(s) → s'`. Như vậy, mỗi neighbour được xét hai phương án: **PATH 1** là bước lưới thông thường `s → s'`, còn **PATH 2** là đường tắt `parent(s) → s'` khi có line of sight.

Vì không gian tìm kiếm là any-angle, Theta\* bắt buộc dùng Euclidean heuristic. Mã nguồn chủ động không cho ghi đè bằng octile distance, vì octile có thể overestimate một đoạn đi thẳng và làm mất tính admissible. Nhìn sơ đồ minh họa bên phải: khi có supercover LOS, đường tắt **PATH 2** (`p → s'`, cost `√5 ≈ 2,24`) ngắn hơn bước lưới **PATH 1** (`p → s → s'`, cost `1 + √2 ≈ 2,41`). Trên bản đồ thực tế `16room_000[0]`, nhờ cơ chế này mà A\* có cost 92,01 còn Theta\* rút xuống còn 87,97.

### Slide 16 — Supercover LOS — 4 quy tắc *(7:30–8:45)*
Điểm tinh tế nhất của cài đặt nằm ở **supercover LOS** với bốn quy tắc: hai endpoint phải free; mọi ô mà đoạn thẳng đi qua hoặc chạm vào đều phải free; nếu đoạn thẳng chạm góc của một obstacle cell thì trả `false` (lựa chọn bảo thủ); và nếu chỉ đi qua giao điểm của bốn ô free thì hợp lệ.

Quy tắc thứ ba cần xử lý cẩn thận: nếu hiểu nhầm thành "từ chối mọi góc", toàn bộ bước chéo đơn vị sẽ bị loại và Theta\* tự động suy biến thành tìm kiếm 4-connected. Và trên lưới 3×3 bên phải — với `s = (1,0)`, `g = (0,1)` và obstacle tại `(0,0)` — đoạn chéo thẳng dài √2 chạm đúng góc obstacle nên bị loại; path hợp lệ dài 2,0. Đây không phải bug mà là hệ quả trực tiếp của quy tắc no-corner-cutting.

### Slide 17 — Animation: A\* vs Theta\* (`theta.mp4`) *(8:45–8:59)*
**[CUE 8:45 — bật `theta.mp4`, dài 14 giây; giữ frame cuối khi hết clip.]**

Trên cùng một bản đồ, panel trái là đường đi theo lưới của A\* và panel phải là đường any-angle nối waypoint của Theta\*. Số expanded của Theta\* khá gần A\* (1.208 so với 1.093), nhưng nó phải gọi LOS tới **4.608 lần**. Đoạn cuối clip minh họa lại phản ví dụ 3×3: đoạn √2 bị từ chối vì chạm góc `(0,0)`, buộc path phải vòng qua `(1,1)` với cost 2,0.

### Slide 18 — Theta\* — lợi ích và cái giá *(8:59–9:45)*
Trên toàn bộ 70 scenario, Theta\* tìm được path ngắn hơn A\* ở **60/70** scenario (10 scenario hòa và không có scenario nào dài hơn), với median gap tổng thể là **−4,53%**. Cần nhấn mạnh: gap âm chỉ phản ánh việc any-angle path ngắn hơn grid path, không phải Theta\* "vượt tối ưu" trên cùng một search space. Đổi lại, thời gian chạy chậm hơn A\* khoảng **4,4–5,5 lần**.

### Slide 19 — Độ phức tạp & validation *(9:45–10:35)*
Độ phức tạp của Theta\* là `O(|V| log |V| + |V|·L)` thời gian (với `L` là chiều dài đoạn thẳng được kiểm tra LOS) và `O(|V|)` bộ nhớ. Vì số expanded khá sát A\*, chính chi phí LOS check là yếu tố chi phối runtime.

Bên phải là hàm `update_vertex`: ở cả nhánh `PATH 2` lẫn `PATH 1`, thuật toán chỉ cập nhật `g[s']` và `parent[s']` khi ứng viên mới `c` thực sự nhỏ hơn `g[s']`. Bộ kiểm chứng độc lập cũng kiểm tra lại LOS cho từng đoạn thẳng trong path trả về (xuyên obstacle, chạm góc, và đi qua giao điểm 4 ô free).

### Slide 20 — Kết luận phần Theta\* *(10:35–11:53)*
Tóm lại, Theta\* rút ngắn đường đi khoảng 4,5% theo median nhờ any-angle segment, đổi lại chi phí kiểm tra LOS lớn và không có global optimality guarantee. Thuật toán phù hợp khi ứng dụng ưu tiên quỹ đạo mượt, ít góc rẽ; còn nếu cần đường đi tối ưu tuyệt đối trên lưới, ta nên chọn A\* hoặc JPS.

Câu hỏi tiếp theo là: làm sao vẫn giữ nguyên tính tối ưu trên lưới nhưng cắt giảm mạnh số node mở rộng? Mời bạn Trần Minh Triết trình bày phần JPS.

---

## Phần 04: Jump Point Search (11:53–17:03)

### Slide 21 — Phần 04: JPS *(11:53–11:58)*
*(Chuyển sang Phần 04 — JPS.)*

### Slide 22 — JPS — pruning đối xứng *(11:58–12:35)*
Mình là Trần Minh Triết, phụ trách phần Jump Point Search (JPS). Vấn đề lớn nhất của A\* trên uniform grid là tính đối xứng: có rất nhiều thứ tự bước ngang/chéo khác nhau cho cùng một optimal cost, và A\* phải mở rộng hàng loạt ô trung gian để xét lặp lại các tổ hợp đó.

JPS loại bỏ sự đối xứng này bằng cách chỉ giữ **natural neighbor** và **forced neighbor** rồi prune toàn bộ phần còn lại, sau đó nhảy thẳng dọc theo hướng đi cho đến khi gặp một **jump point** hoặc goal. Theo đúng quy tắc **no-corner-cutting** của dự án, bước chéo không có forced neighbor; chỉ bước thẳng mới phát sinh forced neighbor (cả trực giao và chéo) khi obstacle chặn đường đi vòng tự nhiên.

### Slide 23 — Jump point, proof & complexity *(12:35–13:10)*
Một ô là jump point khi nó là goal, có forced neighbor, hoặc khi nhảy chéo mà một trong hai tia nhảy thẳng phụ tìm thấy jump point. Theo phác thảo chứng minh, mọi optimal path đều có thể biến đổi về dạng canonical optimal path mà các điểm rẽ đều là jump point; vì vậy JPS thực chất là A\* chạy trên một jump-point graph đã nén mà vẫn bảo toàn tính tối ưu. Nếu bỏ sót forced diagonal, thuật toán có thể mất tối ưu — nhóm có riêng một unit test 3×3 cho trường hợp này.

Về độ phức tạp, JPS tốn `O(|V_J| log |V_J| + C_scan)` thời gian và `O(|V_J|)` bộ nhớ. Trong worst case (khi hầu hết mọi ô đều là jump point), độ phức tạp quay về ngang bằng A\*.

### Slide 24 — Animation: A\* vs JPS (`jps.mp4`) *(13:10–13:22)*
**[CUE 13:10 — bật `jps.mp4`, dài 12 giây; giữ frame cuối khi hết clip.]**

Clip đặt A\* bên trái và JPS bên phải trên cùng `16room_000` scenario 0. A\* mở rộng 1.093 node, còn JPS chỉ mở rộng đúng **35 node** (15 jump point) nhưng vẫn tìm được cùng optimal path với cost 92,01. Các tia cam là các lần jump. Lưu ý clip minh họa theo tiến trình node chứ không theo thời gian thực; số runtime thật nằm trong slide benchmark ngay sau đây.

### Slide 25 — JPS — ít node hơn, nhanh hơn *(13:22–14:20)*
Trên toàn bộ 70 scenario TEST (JPS-focused run), JPS giảm median expanded node từ **51.902,5** xuống chỉ còn **514,5** (tỉ số paired median **109,4×**), và giảm median runtime từ 604,3 ms xuống 39,8 ms — tương đương median speedup **16,63×** với `p = 3,64 × 10⁻¹³`. Cả A\* và JPS đều đạt đúng reference optimum 70/70.

Tuy nhiên, trên biểu đồ log-log có thể thấy lợi thế phụ thuộc mạnh vào cấu trúc bản đồ: trên mê cung hẹp `maze512-1-0`, mỗi chỗ rẽ đều là jump point nên expansion ratio chỉ khoảng 3,6×; ngược lại ở bản đồ thông thoáng như `maze512-32-0`, ratio vượt hơn 1.400×.

### Slide 26 — Ablation: cache & density *(14:20–15:40)*
Có hai kết quả ablation rất đáng chú ý. Thứ nhất là **online jump cache**: bật cache giúp giảm khoảng **9,8%** số ô phải quét trên bản đồ room, nhưng lại làm **tăng runtime** trong Python (`p = 1,55 × 10⁻⁹`) do chi phí tạo tuple key và tra cứu dictionary, nên mặc định nhóm tắt cache.

Thứ hai là thí nghiệm **obstacle density** từ 5% đến 40%: từ 5–30%, mật độ càng tăng thì số node mở rộng và thời gian càng tăng. Riêng điểm 40% cho thấy mức tăng tốc biểu kiến do hiệu ứng **percolation** khiến connected component chứa start–goal co lại, kéo median path cost giảm từ 41,4 xuống 19,0. Vì vậy luôn phải đọc runtime kèm path length.

### Slide 27 — Kết luận phần JPS *(15:40–17:03)*
Tóm lại, JPS là thuật toán nhanh nhất trong bộ benchmark: 35 node so với 1.093 ở scenario minh họa, và vượt trội trên cả 70/70 scenario. Tuy nhiên lợi thế phụ thuộc vào map geometry, worst case vẫn là A\*, và bài học từ jump cache cho thấy phải luôn đo thực tế trên implementation cụ thể.

Tiếp theo, liệu một metaheuristic như ACO có cạnh tranh được với các thuật toán heuristic search này không? Mời bạn Nguyễn Hoàng Quốc Tuấn trình bày.

---

## Phần 05: Ant Colony Optimization (17:03–22:31)

### Slide 28 — Phần 05: ACO *(17:03–17:08)*
*(Chuyển sang Phần 05 — ACO.)*

### Slide 29 — ACO — học đường đi từ pheromone *(17:08–17:50)*
Mình là Nguyễn Hoàng Quốc Tuấn, phụ trách phần ACO và biến thể informed ACO. Khác với ba thuật toán trước, ACO xây dựng lời giải theo cơ chế stochastic: mỗi ant xuất phát từ start và lần lượt chọn neighbour hợp lệ chưa từng ghé thăm theo xác suất tỉ lệ với `τ^α · η^β`, trong đó `τ` là pheromone trên directed edge và `η` là heuristic information.

Thuật toán chống chu trình bằng cách cấm đi lại ô đã ghé, xem ngõ cụt là một lần construction thất bại, sau đó bay hơi pheromone và chỉ deposit dọc theo best-so-far path. Để không phải duyệt toàn bộ cạnh trên bản đồ 512×512, nhóm lưu bảng pheromone thưa kết hợp bay hơi lazy. Lưu ý rằng ACO không có khái niệm expanded node, nên báo cáo dùng `evaluations` (số path hoàn chỉnh, hợp lệ) và ghi `expanded = n/a`.

### Slide 30 — ACO naive & ý nghĩa hội tụ *(17:50–18:30)*
Ở biến thể **ACO naive**, heuristic được định nghĩa là `η = 1 / (1 + d)` với `d` là octile distance tới goal. Vấn đề là trên lưới 512×512, `d` lên tới hàng trăm nên trọng số giữa các ô lân cận gần như bằng nhau; trước khi tìm thấy đường đi hoàn chỉnh đầu tiên, đàn kiến di chuyển gần như random walk.

Chi phí mỗi vòng là `O(n_ants · L)`. Ngoài ra, "hội tụ" trong báo cáo chỉ có nghĩa là best-so-far cost giảm qua các vòng trong budget 500 ms (báo cáo median/IQR qua nhiều seed), chứ không chứng minh thuật toán đã tìm thấy global optimum.

### Slide 31 — Informed ACO — hybrid A\*–ACO *(18:30–19:10)*
Để khắc phục tính phụ thuộc scale đó, biến thể **informed ACO** thay `η` bằng dạng excess-cost: `η = 1 / (1 + c(u,v) + h(v) − h(u))`, với `h` là octile distance hoặc exact cost-to-go từ Dijkstra. Nhờ vậy, mọi bước đi nằm trên optimal path đều có `delta = 0`, bất kể kích thước bản đồ. Biến thể dùng Dijkstra tốn khoảng 2 MiB cho mảng potential và thời gian tiền xử lý không nằm trong search timer — vì vậy đây là một phương pháp **hybrid A\*–ACO**, không phải pure metaheuristic.

### Slide 32 — Animation: Informed ACO (`aco.mp4`) *(19:10–19:22)*
**[CUE 19:10 — bật `aco.mp4`, dài 12 giây; giữ frame cuối khi hết clip.]**

Clip minh họa một seed duy nhất (seed 0) của informed ACO với `β = 2,5` trong 13 vòng lặp: từ cost ban đầu khoảng 113,57 giảm xuống còn 94,01 — cách optimal cost 92,01 của A\* khoảng 2,17%. Lưu ý đây là một seed minh họa; trên figure hội tụ 10 seed của báo cáo, bản informed thành công 10/10 trong khi ACO naive thất bại 0/10.

### Slide 33 — ACO naive vs informed *(19:22–20:10)*
Kết quả trên 70 scenario TEST (30 seed, budget 500 ms) cho thấy sự khác biệt rất rõ:
- **ACO naive** chỉ đạt **1,4%** thành công (30/2.100 run, 0% trên maze).
- **ACO-Octile (β=8)** cải thiện phần nào nhưng vẫn chỉ đạt **19,7%**.
- **ACO-Dijkstra (β=8)** đạt **98,6%** (100% trên room, 96,7% trên maze) với median gap chỉ **0,24%**.

Điểm rất đáng chú ý là trường hợp thất bại duy nhất (0/30 run) nằm ở **`maze512-1-0` scenario 9**. Nguyên nhân không phải do budget hay potential, mà vì chính optimal path dài tới **4.288 ô**, vượt quá `step_limit = 4.160` trong cài đặt ACO. Vì vậy mình nhấn mạnh lại: báo cáo luôn tách bạch pure ACO và hybrid informed ACO.

### Slide 34 — Tuning β — tham số chi phối *(20:10–20:45)*
Trên tập TUNE riêng (12 scenario room, 300 ms), `β` là tham số chi phối mạnh nhất: tăng từ `β = 1` (31,7% success, gap 0,847) lên `β = 8` đạt 100% success và gap 0,0005. Ngược lại, thay đổi `α`, `ρ` hay `n_ants` đều giữ nguyên tỉ lệ thành công ở 78,3%. Điều đó khẳng định chất lượng ACO trên lưới lớn phụ thuộc chủ yếu vào trọng số hướng dẫn của heuristic.

### Slide 35 — Hội tụ & peak memory *(20:45–21:30)*
Bên trái là đường cong hội tụ trên `16room_000[0]` (10 seed): dải IQR của informed ACO giảm dần trong budget 500 ms, trong khi ACO naive không tìm được path nào (0/10). Một seed tốt không thể dùng để kết luận đã đạt optimum.

Bên phải là đo peak memory bằng subprocess độc lập: Python interpreter kèm bản đồ chiếm khoảng 19,2 MiB; các thuật toán A\*, Theta\*, JPS hầu như không tăng thêm đáng kể, còn ACO-Dijkstra thêm đúng **2,0 MiB** cho mảng cost-to-go `512×512` kiểu double 8-byte.

### Slide 36 — Kết luận phần ACO *(21:30–22:31)*
Tóm lại, pure ACO không cạnh tranh được ở quy mô này (1,4% thành công), và biến thể informed chỉ thực sự mạnh khi được cung cấp exact potential — tức là đã trở thành hybrid A\*–ACO. Theo đúng tinh thần No Free Lunch, ta không thể khẳng định một thuật toán duy nhất luôn tối ưu trong mọi trường hợp; mọi kết luận phải gắn rõ với bài toán, thông tin đầu vào và metric đo lường.

Tiếp theo, bạn Lê Quang Minh sẽ trình bày phần kết luận tổng quát.

---

## Phần 06: Kết luận tổng quát (22:31–23:25)

### Slide 37 — Phần 06: Kết luận *(22:31–22:35)*
*(Chuyển sang Phần 06 — Kết luận.)*

### Slide 38 — Kết luận tổng quát *(22:35–22:55)*
Nhìn lại toàn bộ benchmark, không có một thuật toán nào tối ưu trên mọi tiêu chí:
- **A\* và JPS** đều tối ưu trên 70/70 scenario; trong đó JPS nhanh hơn rõ rệt (median speedup **16,63×**), nhưng mức lợi thế phụ thuộc mạnh vào map geometry.
- **Theta\*** tạo ra any-angle path ngắn hơn khoảng **4,5%** theo median, đánh đổi bằng chi phí LOS và không có đảm bảo tối ưu toàn cục.
- **ACO thuần** rất yếu trên bản đồ lớn (**1,4%** thành công), chỉ bản **informed ACO với Dijkstra potential (β=8)** mới đạt **98,6%** thành công và gap **0,24%**.

Vì vậy, đánh giá phải dựa trên đầy đủ bộ metric: cost, gap, runtime, expanded/evaluations, success rate và peak memory.

### Slide 39 — Giới hạn & hướng phát triển *(22:55–23:15)*
Về giới hạn, nghiên cứu mới chạy 10 scenario mỗi map trên một máy bằng Python thuần; riêng `step_limit = 4.160` của ACO nhỏ hơn optimal path của `maze512-1-0[9]` (4.288 ô); Theta\* chưa có exact any-angle reference; và phần mở rộng 3D SPSO chưa được triển khai.

Hướng phát triển tiếp theo là bổ sung GA/PSO trên benchmark rộng hơn, cài đặt bằng ngôn ngữ biên dịch để tách ảnh hưởng constant factor của Python, thêm exact any-angle reference (như visibility graph), và thiết kế potential hiệu quả hơn cho informed ACO.

### Slide 40 — Cảm ơn! *(23:15–23:25)*
Cảm ơn thầy/cô và các bạn đã theo dõi bài trình bày của nhóm mình!
