# Phần trình bày của Lê Quang Minh

**Video:** Pathfinding — tổng 23:25 (trần 25:00).

**Phần phụ trách:** Theta* + LOS và kết luận tổng quát.

**Mốc chính:** Theta* 6:40–11:53; cue 8:45 (14s); kết luận phần Theta* nằm cuối mục Theta*; kết luận tổng quát 22:31–23:25.

> Đọc các đoạn văn; các dòng `[CUE ...]` là ghi chú dựng, không đọc.
> Clip animation ngắn hơn phần lời: khi clip hết, giữ frame cuối và tiếp tục nói.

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



## 22:31–23:25 — Lê Quang Minh: Kết luận tổng quát

Mình xin chốt phần tổng kết của nhóm.

Thông điệp cuối cùng: không có thuật toán nào thắng mọi nơi. A\* và JPS bảo đảm tối ưu trên grid; Theta\* đổi ràng buộc để lấy any-angle path ngắn hơn nhưng trả giá bằng LOS; ACO thuần yếu trên lưới lớn, còn informed ACO chỉ cạnh tranh khi được cấp potential mạnh. Nhóm báo cáo đủ cost, gap, runtime, expanded/evaluations, success rate và memory; mọi kết luận được đặt trong map family và metric cụ thể.

Giới hạn: 10 scenario mỗi map, một máy, Python, ACO budget 500 ms, và chưa làm phần mở rộng 3D SPSO. Hướng phát triển gồm thêm GA/PSO, benchmark lớn hơn, implementation biên dịch, exact any-angle reference và potential tốt hơn cho ACO. Cảm ơn thầy/cô và các bạn đã theo dõi.

---

