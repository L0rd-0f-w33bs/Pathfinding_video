# Phần trình bày của Nguyễn Hoàng Quốc Tuấn

**Video:** Pathfinding — tổng ~23:25 (trần 25:00).

**Phần phụ trách:** ACO và informed ACO (Slide 28–36).

**Mốc chính:** ACO 17:03–22:31; cue animation 19:10 (`aco.mp4`, 12s).

> Đọc các đoạn lời thoại dưới từng slide; các dòng `[CUE ...]` là ghi chú dựng/chuyển slide, không đọc.
> Khi clip animation kết thúc sớm hơn phần lời, giữ frame cuối và tiếp tục nói.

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
