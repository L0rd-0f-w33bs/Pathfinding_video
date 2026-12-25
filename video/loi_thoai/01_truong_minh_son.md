# Phần trình bày của Trương Minh Sơn

**Video:** Pathfinding — tổng ~23:25 (trần 25:00).

**Phần phụ trách:** Mở đầu (Slide 01–06) và A\* (Slide 07–13).

**Mốc chính:** Mở đầu 0:00–2:15; A\* 2:15–6:40; cue animation 3:15 (`astar.mp4`, 10s).

> Đọc các đoạn lời thoại dưới từng slide; các dòng `[CUE ...]` là ghi chú dựng/chuyển slide, không đọc.
> Khi clip animation kết thúc sớm hơn phần lời, giữ frame cuối và tiếp tục nói.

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
