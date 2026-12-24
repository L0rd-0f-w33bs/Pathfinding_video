# Pathfinding — video deliverables

Toàn bộ file video/animation và tool render đã được tách khỏi repo
`Pathfinding`. Repo `Pathfinding` đã được khôi phục về trạng thái ban đầu
(`git status` sạch); các thay đổi trace hook tạm thời được lưu dưới dạng patch.

## Cấu trúc

- `video/` — clip, still, trace, manifest, kịch bản và bản lời thoại theo người.
- `video/Pathfinding_Slides.pptx` — slide thuyết trình 40 slide theo design DE261 (33 nội dung + Mục lục + 6 section opener, mỗi mục một màu riêng; callout kết luận dùng màu chương).
- `video/Pathfinding_Slides.pdf` — bản PDF xem nhanh.
- `fonts/Inter/` — font Inter dùng trong deck (SIL OFL 1.1); cài nếu máy chưa có.
- `scripts/video/` — script tạo trace/render đã dùng.
- `trace_hooks.patch` — diff trace hook optional của 5 file thuật toán.

## Clip chính

- `video/clips/astar.mp4`
- `video/clips/theta.mp4`
- `video/clips/jps.mp4`
- `video/clips/aco.mp4`

## Kịch bản

- `video/LOI_THOAI_25_PHUT.md`
- `video/KE_HOACH_SLIDE_25_PHUT.md` — kế hoạch nội dung/hình ảnh/bullet cho 33 slide gốc; deck hiện có thêm Mục lục và 6 section opener.
- `video/loi_thoai/` — bốn bản tách riêng.

## Tái tạo animation

Không sửa repo `Pathfinding` gốc. Nếu cần render lại, tạo một bản copy và áp
patch:

```bash
cp -r /home/minhle/WORK/Pathfinding /home/minhle/WORK/Pathfinding_render
cd /home/minhle/WORK/Pathfinding_render
git apply ../Pathfinding_video/trace_hooks.patch
cp -r ../Pathfinding_video/scripts/video scripts/video
PYTHONPATH=src ../.report-tools/venv/bin/python scripts/video/make_traces.py
../.report-tools/venv/bin/python scripts/video/render_clips.py
```

Ghi chú: `video/README.md` mô tả nội dung, số liệu và các lưu ý khi ghép.

## Dựng lại slide

```bash
cd /home/minhle/WORK/Pathfinding_video
../.report-tools/venv/bin/python scripts/video/make_slides.py
```

Script dùng `video/slide_assets/`, `video/stills/` và `video/clips/`; không cần
chạy lại animation.
