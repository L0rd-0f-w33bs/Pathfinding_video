# Phần trình bày của Trương Minh Sơn

**Video:** Pathfinding — tổng 23:25 (trần 25:00).

**Phần phụ trách:** A* (và phần mở đầu/bài toán/benchmark).

**Mốc chính:** Mở đầu 0:00–2:15; A* 2:15–6:40; cue 3:15 (10s); kết luận phần A* nằm cuối mục A*.

> Đọc các đoạn văn; các dòng `[CUE ...]` là ghi chú dựng, không đọc.
> Clip animation ngắn hơn phần lời: khi clip hết, giữ frame cuối và tiếp tục nói.

---

## 0:00–2:15 — Trương Minh Sơn: Mở đầu, bài toán, benchmark

**[Title card: Trương Minh Sơn — A\*; nhóm mình gồm 4 thành viên.]**

Xin chào thầy/cô và các bạn. Mình là Trương Minh Sơn, phụ trách phần A\*. Nhóm mình hôm nay trình bày Chủ đề 4 — so sánh metaheuristics với heuristic search trên bài toán tìm đường trên lưới. Bốn thuật toán được so sánh là A\*, Theta\*, JPS và ACO. Bộ dữ liệu là MovingAI: bảy bản đồ 512×512, hai họ room và maze, tổng cộng 70 scenario.

Bài toán được phát biểu như sau. Cho một lưới 8-connected; mỗi ô là free hoặc obstacle; start và goal là hai ô free. Bước ngang hoặc dọc có chi phí 1, bước chéo có chi phí √2, và **không được cắt góc**. Một path là dãy ô liên tiếp từ start đến goal; chi phí của path là tổng chi phí các bước, và mục tiêu là tìm path hợp lệ có chi phí nhỏ nhất.

Có hai điểm cần nói rõ ngay. Thứ nhất, Theta\* không giữ ràng buộc “mỗi bước là một ô kề”; nó cho phép nối hai waypoint bằng một đoạn thẳng nếu đoạn đó có line of sight. Đó là một search space khác, nên khi so sánh cost phải nhớ Theta\* đang giải bài toán any-angle. Thứ hai, ACO là thuật toán stochastic: mỗi lần chạy cho một lời giải xấp xỉ, nên phải chạy nhiều seed và báo median, IQR thay vì chọn run tốt nhất.

Benchmark gồm 70 scenario, 10 scenario mỗi map. A\*, Theta\* và JPS chạy một lần mỗi scenario; ACO chạy 30 seed với budget 500 ms. Các metric là cost, optimality gap so với A\*, runtime, expanded node hoặc evaluations, success rate và peak memory. Nhóm dùng median và IQR, có kiểm định paired; code chỉ dùng Python standard library và có 145 unit test. A\* và JPS khớp reference optimum của MovingAI trên 70/70 scenario.

Câu hỏi xuyên suốt của video là: cái gì tối ưu, cái gì nhanh, và cái gì thực sự dùng được? Mình sẽ bắt đầu với A\*.

---



## 2:15–6:40 — Trương Minh Sơn: A\*

### Trước animation: 2:15–3:15

A\* là graph search có thông tin. Với mỗi node, nó lưu `g` là chi phí tốt nhất đã biết từ start, và `h` là ước lượng chi phí còn lại tới goal. Priority là `f(n) = g(n) + h(n)`. Open list là một min-heap; closed set ghi các node đã expanded. Nhóm mình dùng lazy deletion: khi một node được push với `g` tốt hơn, entry cũ vẫn nằm trong heap và bị bỏ qua lúc pop. Tie-break ưu tiên `h` nhỏ hơn khi `f` bằng nhau; cách này không đổi tính tối ưu nhưng giảm số node phải mở rộng.

Heuristic ở đây là **octile distance**: với `dx` và `dy`, `h = max(dx,dy) + (√2 − 1) × min(dx,dy)`. Đó là chi phí rẻ nhất để đi hết displacement trên lưới không có obstacle, nên obstacle chỉ có thể làm true cost tăng lên.

### [CUE 3:15 — bật `astar.mp4`, dài 10 giây]

Trong lúc animation chạy, các ô xanh là node đã mở rộng, các ô vàng là frontier — những node đang chờ trong open list, còn ô trắng là node đang xét. Đường đỏ xuất hiện khi A\* pop goal. Các con số bên phải là số node thật đã mở rộng. Video đang chạy trên một vùng 88×88 ô của `16room_000`; số `expanded` là của toàn bản đồ 512×512, không phải của vùng nhỏ.

### Sau animation: 3:25–6:40

Có ba tính chất làm nên tính đúng của A\*. Thứ nhất, octile là admissible: nó không bao giờ lớn hơn chi phí thật còn lại. Thứ hai, octile là consistent: với mọi cạnh hợp lệ thì `h(u) ≤ c(u,v) + h(v)`, và chiều ngược lại cũng đúng. Điều này kéo theo hệ quả: khi một node được pop khỏi open list, `g` của nó là cuối cùng; mỗi node bị expanded tối đa một lần. Thứ ba, vì `h(goal) = 0`, lần đầu goal được pop, A\* đã có path tối ưu.

Độ phức tạp của A\* với binary heap là `O(|E| log |V|)` thời gian và `O(|V|)` bộ nhớ. Trong cài đặt, mỗi node có tối đa tám cạnh đi ra; phần tốn thời gian chủ yếu là heap và hash table trên open list. Tie-break theo `h` nhỏ hơn thường giảm expanded node, nhưng không thay đổi optimality.

Kết quả kiểm chứng: A\* khớp `optimal_distance` của MovingAI trên toàn bộ 70 scenario, sai số 0. Trên scenario 0 trong clip, A\* mở rộng 1.093 node và trả cost 92,01. A\* cũng là baseline để tính optimality gap cho các thuật toán còn lại: A\* và JPS có gap 0; Theta\* có thể có gap âm vì nó tìm trong không gian any-angle.

### Kết luận phần A\*

A\* là baseline: tối ưu, dễ cài, dễ diễn giải và là reference để tính gap. Nó mở rộng nhiều node hơn JPS nhưng đơn giản, tổng quát; Theta\*, JPS và ACO đều được so sánh với A\* như mốc tối ưu. Nếu cần một lời giải chắc chắn và code dễ kiểm chứng, A\* vẫn là lựa chọn tự nhiên.

Câu hỏi tiếp theo: nếu cho phép path any-angle thì sao? Mời bạn Lê Quang Minh trình bày Theta\*.

---

