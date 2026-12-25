# Phần trình bày của Lê Quang Minh

**Video:** Pathfinding — tổng ~23:25 (trần 25:00).

**Phần phụ trách:** Theta\* & LOS (Slide 14–20) và Kết luận tổng quát (Slide 37–40).

**Mốc chính:** Theta\* 6:40–11:53; cue animation 8:45 (`theta.mp4`, 14s); Kết luận tổng quát 22:31–23:25.

> Đọc các đoạn lời thoại dưới từng slide; các dòng `[CUE ...]` là ghi chú dựng/chuyển slide, không đọc.
> Khi clip animation kết thúc sớm hơn phần lời, giữ frame cuối và tiếp tục nói.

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
