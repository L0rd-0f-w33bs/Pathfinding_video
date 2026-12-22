# Phần trình bày của Trần Minh Triết

**Video:** Pathfinding — tổng 23:25 (trần 25:00).

**Phần phụ trách:** JPS.

**Mốc chính:** JPS 11:53–17:03; cue 13:10 (12s); kết luận phần JPS nằm cuối mục JPS.

> Đọc các đoạn văn; các dòng `[CUE ...]` là ghi chú dựng, không đọc.
> Clip animation ngắn hơn phần lời: khi clip hết, giữ frame cuối và tiếp tục nói.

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

