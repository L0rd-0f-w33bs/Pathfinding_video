# Phần trình bày của Nguyễn Hoàng Quốc Tuấn

**Video:** Pathfinding — tổng 23:25 (trần 25:00).

**Phần phụ trách:** ACO + informed ACO.

**Mốc chính:** ACO 17:03–22:31; cue 19:10 (12s); kết luận phần ACO nằm cuối mục ACO.

> Đọc các đoạn văn; các dòng `[CUE ...]` là ghi chú dựng, không đọc.
> Clip animation ngắn hơn phần lời: khi clip hết, giữ frame cuối và tiếp tục nói.

---

## 17:03–22:31 — Nguyễn Hoàng Quốc Tuấn: ACO và informed ACO

### Trước animation: 17:03–19:10

Mình là Nguyễn Hoàng Quốc Tuấn, phụ trách ACO. ACO xây dựng path một cách stochastic. Mỗi ant bắt đầu tại start, lặp lại việc chọn một neighbour hợp lệ chưa ghé thăm, với xác suất tỉ lệ với `τ^α · η^β`: `τ` là pheromone trên cạnh, `η` là heuristic information. ACO naive dùng `η = 1/(1 + d)` với `d` là octile distance từ ô kế tiếp tới goal; sau mỗi vòng, pheromone bay hơi và được deposit dọc theo best-so-far path. Code thực hiện cycle prevention, xử lý dead end, và dùng pheromone thưa với lazy evaporation để tránh đụng tới toàn bộ cạnh của lưới 512×512.

Chi phí mỗi vòng là `O(n_ants · L)`, với `L` là chiều dài path: mỗi ant chọn tối đa tám neighbour tại mỗi bước. ACO không có đại lượng expanded node; báo cáo dùng `evaluations` — số path hoàn chỉnh, hợp lệ — và ghi `expanded = n/a`. Đây là điểm rất quan trọng khi so sánh với A\*: không được bịa ra expanded cho ACO.

“Hội tụ” của ACO trong báo cáo có nghĩa là best-so-far cost giảm theo iteration, với median/IQR trên nhiều seed. Nó **không** phải chứng minh đã tới global optimum; một đường cong đi ngang có thể chỉ có nghĩa budget đã hết.

Có hai biến thể. ACO naive dùng heuristic scale-dependent `η = 1/(1+d)`: trên lưới 512×512, `d` lên hàng trăm, nên các weight của neighbour gần như bằng nhau trước khi có path đầu tiên; colony gần như random walk. Informed ACO thay `η` bằng excess-cost: `η = 1/(1 + c(u,v) + h(v) − h(u))`, với `h` là octile hoặc exact cost-to-go từ Dijkstra. Biến thể Dijkstra là **hybrid A\*–ACO**, không phải ACO thuần. Phần preprocessing Dijkstra bị loại khỏi ACO search timer và tốn khoảng 2 MiB cho mảng potential.

### [CUE 19:10 — bật `aco.mp4`, dài 12 giây]

Animation là một seed informed ACO với β=2,5, 13 vòng. Các đường đỏ là best-so-far path; biểu đồ bên phải là cost theo vòng. Ở vòng 1, cost khoảng 113,57; sau 13 vòng còn 94,01. A\* optimum của scenario này là 92,01, nên gap cuối khoảng 2,17%. Đây là minh họa một seed, không phải median của 10 seed trong figure hội tụ. Trong figure hội tụ của báo cáo, naive ACO thất bại 0/10 run trên scenario này; informed Dijkstra thành công 10/10. Mình cũng ghi rõ trên hình: informed là hybrid A\*–ACO.

### Sau animation: 19:22–22:31

Kết quả chính thức trong báo cáo dùng cấu hình mạnh hơn: informed Dijkstra, β=8, 30 seed, budget 500 ms. Khi đó ACO đạt 98,6% success tổng thể — 100% trên room và 96,7% trên maze — median gap 0,24%. Run fail duy nhất là `maze512-1-0` scenario 9, nơi cả 30 run đều fail. Đổi lại, nó tốn khoảng 2 MiB cho potential, và preprocessing Dijkstra không nằm trong search timer; nếu tính full operational cost, lợi thế sẽ nhỏ hơn.

Còn pure ACO thì sao? ACO naive, β=2,5, chỉ giải được 30/2.100 run, tức 1,4%, và 0% trên maze. Lý do không phải path không hợp lệ, mà là colony hiếm khi tìm thấy một path hoàn chỉnh trước khi budget hết. Inform variant với octile potential cũng kém: 31,9% success trên room và 3,3% trên maze. Chỉ khi potential là exact Dijkstra cost-to-go thì ACO mới tiến gần tối ưu. Vì vậy báo cáo tách rõ pure ACO và informed ACO, không trình bày informed như “ACO thuần”.

Trên TUNE, β là tham số chi phối: β=1 cho 31,7% success, gap 0,847; β=8 cho 100% success, gap 0,0005; α, ρ và `n_ants` thay đổi ít hơn nhiều. Chất lượng ACO trên lưới lớn phụ thuộc chủ yếu vào **heuristic information**, không chỉ vào số ant.

Vậy ACO có complete hay optimality guarantee không? Không. Nó không có expanded node; chỉ có evaluations. Nó chỉ cạnh tranh khi được cấp cost-to-go mạnh — và khi đó là hybrid. Đây là điểm nhóm muốn làm rõ: so sánh phải nói rõ thuật toán được cấp thông tin gì.

### Kết luận phần ACO

ACO thuần không cạnh tranh được trên benchmark này; informed ACO chỉ thực sự mạnh khi có cost-to-go potential, và khi đó nó là hybrid. Kết quả đó không nói metaheuristic vô dụng: nó nói rằng chất lượng heuristic information và budget quyết định rất nhiều. Với No Free Lunch, kết luận phải theo bài toán và metric, không thể nói A\* luôn thắng hay JPS luôn thắng.

Mời bạn Lê Quang Minh chốt phần tổng kết.

---

