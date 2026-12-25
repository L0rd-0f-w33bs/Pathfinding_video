# Phần trình bày của Trần Minh Triết

**Video:** Pathfinding — tổng ~23:25 (trần 25:00).

**Phần phụ trách:** JPS (Slide 21–27).

**Mốc chính:** JPS 11:53–17:03; cue animation 13:10 (`jps.mp4`, 12s).

> Đọc các đoạn lời thoại dưới từng slide; các dòng `[CUE ...]` là ghi chú dựng/chuyển slide, không đọc.
> Khi clip animation kết thúc sớm hơn phần lời, giữ frame cuối và tiếp tục nói.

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
