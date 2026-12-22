# Kịch bản video thuyết trình — Pathfinding

> **Thời lượng dự kiến:** 23:25 (gồm 48 giây animation), trần cứng theo đề là 25:00.  
> **Phong cách:** tiếng Việt, giữ thuật ngữ tiếng Anh của báo cáo (expanded, frontier, optimality gap, LOS, hybrid A*–ACO…).  
> **Quy ước:** `[CUE ...]` là ghi chú cho người dựng/người quay, **không đọc** thành tiếng. Các mốc thời gian là mốc dựng timeline; khi quay có thể xê dịch vài giây, miễn tổng thời lượng từng người vẫn đúng.
> **Bản theo người:** xem thư mục `loi_thoai/` để mỗi thành viên chỉ đọc phần của mình.
> **Clip ngắn hơn lời:** clip animation dài 10–14 giây, còn phần “Trong lúc animation” có thể nói dài hơn. Khi clip chạy hết, bạn giữ frame cuối trên màn hình và tiếp tục nói; không cần dừng lời hay cắt tiếng.

## Tổng quan timeline

| Thời gian | Nội dung | Người | Clip animation |
|---|---|---|---|
| 0:00–2:15 | Mở đầu, bài toán, benchmark | Trương Minh Sơn | — |
| 2:15–6:40 | A\*: thuật toán, chứng minh, độ phức tạp, kết quả, kết luận phần A\* | Trương Minh Sơn | `astar.mp4` — bật tại 3:15, dài 10 giây |
| 6:40–11:53 | Theta\* + LOS: any-angle, phản ví dụ, kết quả, kết luận phần Theta\* | Lê Quang Minh | `theta.mp4` — bật tại 8:45, dài 14 giây |
| 11:53–17:03 | JPS: pruning, jump point, kết quả, kết luận phần JPS | Trần Minh Triết | `jps.mp4` — bật tại 13:10, dài 12 giây |
| 17:03–22:31 | ACO: naive, informed, tuning, hội tụ, kết luận phần ACO | Nguyễn Hoàng Quốc Tuấn | `aco.mp4` — bật tại 19:10, dài 12 giây |
| 22:31–23:25 | Kết luận tổng quát, giới hạn, hướng phát triển | Lê Quang Minh | — |

**Tổng thời lượng từng người:** Sơn 6:40 (≥ 4 phút), Minh 6:07, Triết 5:10, Tuấn 5:28.  
**Ghi chú bắt buộc:** mỗi đoạn mở bằng title card/tên người trình bày trên màn hình; giữ lower-third tên trong suốt đoạn.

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

## 6:40–11:53 — Lê Quang Minh: Theta\* và line of sight

### Trước animation: 6:40–8:45

Mình là Lê Quang Minh, phụ trách Theta\* và LOS. Theta\* mở rộng A\* bằng ý tưởng: nếu node hiện tại `s` có parent `p`, và `p` nhìn thấy một neighbour `s'` qua một đoạn thẳng không đi qua obstacle, thì có thể nối thẳng `p → s'` thay vì đi qua `s`. Trong code, mỗi neighbour được xét hai phương án: PATH 1 là bước lưới `s → s'`; PATH 2 là shortcut `p → s'` nếu LOS hợp lệ. Phương án nào cho `g` nhỏ hơn thì cập nhật parent.

Heuristic của Theta\* là Euclidean. Euclidean admissible trong không gian any-angle, nhưng yếu hơn octile trên lưới; vì vậy Theta\* có thể mở rộng nhiều node hơn A\* ngay cả trước khi tính phí LOS. Code cố tình không nhận octile override, vì octile có thể overestimate một đoạn any-angle và như vậy không admissible.

Điểm tinh tế nhất là **supercover LOS**. Có bốn quy tắc: hai đầu đều free; mọi ô mà đoạn thẳng đi qua hoặc chạm vào đều phải free; nếu đoạn thẳng chạm vào góc của một obstacle cell thì LOS bị từ chối; nếu chỉ đi qua giao điểm của bốn ô free thì LOS hợp lệ. Quy tắc thứ ba là bảo thủ, nhưng nếu hiểu sai — từ chối mọi góc — thì mọi bước chéo đơn vị cũng bị loại, và Theta\* âm thầm suy biến thành search 4-connected. Trong code, nhóm kiểm tra xem góc bị chạm có thuộc obstacle cell hay không, chứ không chỉ kiểm tra “có góc hay không”.

Cần nhớ: Theta\* không có global optimality guarantee. Nó chỉ xét shortcut theo parent và đóng node mà không mở lại, nên không được gọi là “tối ưu any-angle”. Nhóm có một phản ví dụ 3×3 cho quy tắc LOS bảo thủ.

### [CUE 8:45 — bật `theta.mp4`, dài 14 giây]

Trong animation, hai panel là A\* và Theta\* trên cùng bản đồ, cùng start/goal. Panel trái là path lưới của A\*; panel phải là path any-angle của Theta\*, nối các waypoint bằng đoạn thẳng. Số expanded của Theta\* gần A\* — 1.208 so với 1.093 — nhưng nó gọi LOS 4.608 lần. Phần sau của clip là phản ví dụ 3×3: đoạn chéo thẳng từ `(1,0)` tới `(0,1)` có cost √2, nhưng nó đi đúng qua góc obstacle `(0,0)`, nên supercover LOS trả `false`. Đường hợp lệ phải đi vòng qua `(1,1)`, cost 2,0.

### Sau animation: 8:59–11:53

Phản ví dụ này không phải bug. Với no-corner-cutting, đường √2 bị loại; đường cost 2,0 mới là optimum đúng. Quy tắc bảo thủ đánh đổi một shortcut ngắn hơn để giữ path hợp lệ. Ngay cả với LOS ít bảo thủ hơn, Theta\* vẫn không có global optimality guarantee vì nó chỉ cập nhật shortcut theo parent.

Về độ phức tạp, Theta\* vẫn là `O(|V| log |V| + |V|·L)` thời gian nếu tính phí LOS cho mỗi đoạn dài `L`, và `O(|V|)` bộ nhớ. Trong thực tế, số expanded node của Theta\* gần A\*, nên chênh lệch runtime chủ yếu đến từ LOS check. Đó là lý do báo cáo nói Theta\* chậm hơn khoảng 4,4–5,5 lần so với A\* trên hai map family, chứ không phải vì nó mở rộng nhiều node hơn một cách đáng kể.

Kết quả chính: Theta\* trả path ngắn hơn A\* trong 60/70 scenario; median optimality gap tổng thể là −4,53% so với A\*. Gap âm không có nghĩa Theta\* “tốt hơn” A\* trên cùng một search space; nó chỉ có nghĩa path any-angle ngắn hơn path lưới. Đổi lại, Theta\* mất tính tối ưu toàn cục, mất thêm chi phí LOS, và phụ thuộc vào quy tắc LOS. Nếu ứng dụng cần path mượt, ít rẽ, hoặc cần “any-angle” thì Theta\* là một đánh đổi hợp lý. Nếu cần path lưới tối ưu chắc chắn thì A\* hoặc JPS phù hợp hơn.

Về validation, code kiểm tra LOS cho từng segment; test có case đi xuyên obstacle, chạm góc obstacle và đi qua bốn ô free.

### Kết luận phần Theta\*

Theta\* cho path ngắn hơn khoảng 4,5% trên median, nhưng trả giá bằng LOS cost và mất global optimality guarantee. Quy tắc supercover LOS rất quan trọng: nếu quy tắc sai, hoặc Theta\* mất any-angle, hoặc path trở nên không hợp lệ. Mình xem Theta\* là lựa chọn cho ứng dụng cần path mượt/any-angle; nếu cần tối ưu lưới chặt thì không phải công cụ phù hợp.

Câu hỏi tiếp theo là: nếu vẫn giữ path lưới tối ưu, làm sao giảm số node phải mở rộng? Đó là bài toán của JPS. Mời bạn Trần Minh Triết.

---

## 11:53–17:03 — Trần Minh Triết: Jump Point Search

### Trước animation: 11:53–13:10

Mình là Trần Minh Triết, phụ trách JPS. Ý tưởng của JPS là loại bỏ tính đối xứng của shortest path trên uniform grid. Trên lưới 8 hướng, nhiều thứ tự bước khác nhau có thể cho cùng một path; A\* vẫn mở rộng nhiều node trung gian để khám phá các thứ tự đó. JPS thay vì mở rộng từng ô, chỉ mở rộng các **jump point** — những ô mà tại đó path phải rẽ, hoặc là goal. Nó dựa trên predicted neighbor: natural neighbor và forced neighbor. Với bước thẳng, natural neighbor là ô đi thẳng; với bước chéo, natural neighbor là các ô cùng hướng. Forced neighbor xuất hiện khi có obstacle chặn đường detour tự nhiên. Các neighbour còn lại bị prune.

Điểm quan trọng là nhóm cài JPS cho đúng movement model **no-corner-cutting**. Với quy tắc này, bước chéo đến một node không có forced neighbor; bước thẳng mới có forced neighbor theo chiều ngang. Nếu bỏ qua forced diagonal, JPS có thể trả path không tối ưu. Bộ test có một phản ví dụ 3×3 nhỏ cho trường hợp đó.

### [CUE 13:10 — bật `jps.mp4`, dài 12 giây]

Animation này đặt A\* bên trái và JPS bên phải, cùng bản đồ, cùng start/goal. Panel trái: A\* mở rộng 1.093 node. Panel phải: JPS chỉ mở rộng 35 node; các tia cam là các lần jump, các điểm cam là jump point. JPS vẫn trả cùng cost 92,01, tức là cùng path tối ưu với A\*, nhưng số node phải xử lý ít hơn rất nhiều. Lưu ý: animation này minh họa theo số node, không phải theo thời gian thực; runtime thật được báo trong bảng benchmark.

### Sau animation: 13:22–17:03

JPS có proof sketch: từ một optimal path, có thể tạo một canonical optimal path mà mọi turn đều là jump point. Nếu pruning rules đầy đủ — đặc biệt forced neighbor và forced diagonal — thì jump-point graph vẫn chứa optimal path. Vì vậy JPS là A\* trên một không gian tìm kiếm đã được nén.

Độ phức tạp: gọi `|V_J|` là số jump point được sinh và `C_scan` là tổng số cell mỗi lần jump quét. Thời gian là `O(|V_J| log |V_J| + C_scan)`, bộ nhớ `O(|V_J|)`. Trong trường hợp xấu nhất, gần như mọi ô đều là jump point, JPS quay về `O(|E| log |V|)` như A\*. Trên các map có cấu trúc, `|V_J|` nhỏ hơn nhiều so với `|V|`; đó là nguồn gốc của speedup. Nhưng lợi thế phụ thuộc hình học: trên `maze512-1-0`, corridor rộng một ô, mỗi turn đều tạo jump point, median expansion ratio chỉ còn khoảng 3,6 lần; ngược lại, trên `maze512-32-0`, ratio lên tới hàng trăm, thậm chí hàng nghìn lần. Vì vậy báo cáo luôn so sánh theo map family và theo từng map, không gộp trung bình một cách mù quáng.

Trong lần đo JPS riêng trên 70 scenario, JPS có median expanded 514,5 node so với 51.902,5 của A\*, median runtime 39,8 ms so với 604,3 ms, và median per-scenario speedup khoảng 16,63 lần. A\* và JPS đều khớp reference optimum 70/70. Đây là hai lần đo độc lập với main benchmark; báo cáo không lấy runtime của bảng này trừ bảng khác, mà so sánh trong cùng một run.

Một ablation đáng chú ý là jump cache: cache giảm scanned cell khoảng 9,8% trên room map nhưng **runtime lại tăng** trong Python; paired test nghiêng về bản không cache, nên mặc định cache tắt. Bài học là phải đo trên implementation cụ thể.

Một cảnh báo nữa là density scaling: ở 40%, percolation làm component chứa start–goal co lại, nên mọi thuật toán trông như nhanh hơn; đó không phải cải thiện thuật toán. Báo cáo luôn đọc runtime cùng path length.

### Kết luận phần JPS

JPS là thuật toán nhanh nhất trong benchmark này: trên scenario minh họa, 35 node so với 1.093; trên 70 scenario, lợi thế vẫn rất lớn. Nhưng lợi thế phụ thuộc cấu trúc map; worst case vẫn là A\*; cache dù giảm scanned cell lại chậm hơn trong Python. Bài học là luôn đo trên implementation và trên từng map family.

Còn ACO thì sao? Một phương pháp metaheuristic có cạnh tranh được với các heuristic search này không? Mời bạn Nguyễn Hoàng Quốc Tuấn.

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

## 22:31–23:25 — Lê Quang Minh: Kết luận tổng quát

Mình xin chốt phần tổng kết của nhóm.

Thông điệp cuối cùng: không có thuật toán nào thắng mọi nơi. A\* và JPS bảo đảm tối ưu trên grid; Theta\* đổi ràng buộc để lấy any-angle path ngắn hơn nhưng trả giá bằng LOS; ACO thuần yếu trên lưới lớn, còn informed ACO chỉ cạnh tranh khi được cấp potential mạnh. Nhóm báo cáo đủ cost, gap, runtime, expanded/evaluations, success rate và memory; mọi kết luận được đặt trong map family và metric cụ thể.

Giới hạn: 10 scenario mỗi map, một máy, Python, ACO budget 500 ms, và chưa làm phần mở rộng 3D SPSO. Hướng phát triển gồm thêm GA/PSO, benchmark lớn hơn, implementation biên dịch, exact any-angle reference và potential tốt hơn cho ACO. Cảm ơn thầy/cô và các bạn đã theo dõi.

---

## Checklist dựng video

- [ ] Mỗi đoạn mở bằng title card/tên người trình bày; giữ lower-third tên trong suốt đoạn.
- [ ] Đọc ở tốc độ khoảng 145–155 từ/phút; các mốc thời gian trong file chỉ là mốc dựng.
- [ ] Chèn `astar.mp4`, `theta.mp4`, `jps.mp4`, `aco.mp4` đúng cue; clip không có audio.
- [ ] Tiếng Việt, giữ thuật ngữ tiếng Anh như báo cáo; không đọc các ghi chú `[CUE ...]`.
- [ ] Khi nói “số liệu 70 scenario” dùng số của báo cáo; khi nói số trong animation, nói rõ “trên scenario 0” hoặc “trong clip minh họa”.
- [ ] Không đổi “informed ACO” thành “ACO thuần”; không nói Theta\* là tối ưu; không trộn runtime giữa main run và JPS run.
- [ ] Tổng thời lượng phải nằm trong 20–25 phút; mục tiêu 23:25, vẫn dưới trần 25:00.
