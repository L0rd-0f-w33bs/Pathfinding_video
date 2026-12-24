# Video animation assets

Thư mục này chứa animation minh họa được render **từ chính code thuật toán**
của dự án, không phải hình vẽ lại bằng tay.

## Clip

| File | Thời lượng | Nội dung | Số liệu chính |
|---|---:|---|---|
| `clips/astar.mp4` | 10 s | A\* mở rộng frontier, node hiện tại, path cuối | scenario 0: 1.093 expanded, cost 92,01 |
| `clips/theta.mp4` | 14 s | A\* vs Theta\*; inset phản ví dụ supercover LOS 3×3 | Theta\*: 1.208 expanded, cost 87,97, 4.608 LOS calls |
| `clips/jps.mp4` | 12 s | A\* vs JPS; jump point và tia jump | A\* 1.093 expanded; JPS 35 expanded; 15 jump point |
| `clips/aco.mp4` | 12 s | Informed ACO: best-so-far path và đường cong cost | β=2,5, seed 0, 13 vòng; cost 94,01 → gap 2,17% so với A\* 92,01 |

Clip dài tổng cộng 48 giây, không có audio. Không chèn tên người trình bày
trong clip để nhóm tự đặt lower-third tên trên slide/recording.

## Cách đọc số liệu

- Scenario minh họa là `16room_000` scenario 0, cùng scenario với figure ACO
  convergence của báo cáo.
- Các thuật toán chạy trên **toàn bộ bản đồ 512×512**. Khung hình chỉ hiển thị
  viewport 88×88 ô chứa toàn bộ vùng mở rộng và jump ray, nên counter
  `expanded` là số của full-map, không phải của crop.
- Clip A\* – JPS minh họa theo **số node mở rộng**, không phải theo thời gian
  thực; runtime thật nằm trong bảng benchmark.
- Clip Theta\* dùng `supercover` LOS. Phản ví dụ 3×3 cho thấy đoạn chéo √2 bị
  từ chối vì chạm góc obstacle; đường hợp lệ cost 2,0.
- Clip ACO là **informed ACO** (hybrid A\*–ACO, Dijkstra potential), không phải
  ACO thuần. Cấu hình minh họa: β=2,5, seed 0, 13 vòng cố định, không dùng
  time budget. Kết quả chính thức trong báo cáo dùng β=8, 30 seed, 500 ms; xem
  script để tránh nhầm.
- Naive ACO trên scenario này: 0/10 run thành công — theo figure hội tụ của
  báo cáo.

## Cấu trúc thư mục

- `clips/` — bốn clip MP4 1920×1080, 30 fps.
- `Pathfinding_Slides.pptx` — deck 40 slide dựng theo design DE261 (thêm Mục lục và 6 section opener, mỗi mục một màu riêng; callout kết luận dùng màu chương); video được nhúng trong các slide demo.
- `Pathfinding_Slides.pdf` — bản PDF để xem nhanh (video hiển thị poster frame).
- `slide_assets/` — PNG của figure báo cáo, map crop, diagram dùng trong deck.
- `stills/` — still dùng cho slide: `astar_final.png`,
  `theta_vs_astar_final.png`, `theta_los_3x3.png`, `jps_final.png`,
  `aco_final.png`.
- `contact_sheet.png` — ảnh xem nhanh 2×2 bốn clip.
- `traces/` — event trace JSON của từng thuật toán.
- `manifest.json` — scenario, viewport và số liệu tổng hợp.
- `LOI_THOAI_25_PHUT.md` — kịch bản từng người, cue animation, timeline.
- `KE_HOACH_SLIDE_25_PHUT.md` — kế hoạch 33 slide gốc: bullet, hint, visual, cue (deck hiện có thêm Mục lục + section opener).
- `loi_thoai/` — bản tách riêng theo từng thành viên để đọc khi ghi hình.
- `../scripts/video/` — code tạo trace và render.
- `../scripts/video/make_slides.py` — script dựng lại `Pathfinding_Slides.pptx`.

Thư mục `frames/` và `preview/` là thư mục tạm, chỉ xuất hiện khi chạy
`render_clips.py`; bản giao này đã xóa chúng để gọn.

## Tái tạo (tuỳ chọn)

Repo `Pathfinding` gốc đã được khôi phục, không còn trace hook. Muốn render
lại, tạo một bản copy, áp patch rồi chạy:

```bash
cp -r /home/minhle/WORK/Pathfinding /home/minhle/WORK/Pathfinding_render
cd /home/minhle/WORK/Pathfinding_render
git apply ../Pathfinding_video/trace_hooks.patch
cp -r ../Pathfinding_video/scripts/video scripts/video
PYTHONPATH=src ../.report-tools/venv/bin/python scripts/video/make_traces.py
../.report-tools/venv/bin/python scripts/video/render_clips.py
```

Yêu cầu môi trường: Python trong `.report-tools/venv` có Pillow và
`imageio-ffmpeg`; encoder H.264 dùng binary ffmpeg do `imageio-ffmpeg` cung cấp.
Core project vẫn chỉ dùng Python standard library.

## Trace hook

Animation dùng một **trace sink optional** (`algo.trace`), mặc định `None`.
Phần sửa này không còn trong repo gốc; diff được lưu ở
`../trace_hooks.patch`. An toàn nhất là chỉ áp patch lên bản copy.

## Lưu ý khi ghép video

- Thời lượng kịch bản: **23:25**, dưới trần 25:00.
- Cue animation: A\* 3:15, Theta\* 8:45, JPS 13:10, ACO 19:10.
- Kết luận tổng quát cuối video do Lê Quang Minh trình bày.
- Deck đã bỏ lower-third tên thành viên ở chân trang; không chèn lại tên khi
  ghi hình để giữ bố cục sạch.
- Không trộn số `main.csv` với `jps_vs_astar.csv` khi nói runtime.
- Theta\* không phải “tối ưu any-angle”; ACO naive khác informed ACO.
