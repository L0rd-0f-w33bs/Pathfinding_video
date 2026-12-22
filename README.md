# Pathfinding — video deliverables

Toàn bộ file video/animation và tool render đã được tách khỏi repo
`Pathfinding`. Repo `Pathfinding` đã được khôi phục về trạng thái ban đầu
(`git status` sạch); các thay đổi trace hook tạm thời được lưu dưới dạng patch.

## Cấu trúc

- `video/` — clip, still, trace, manifest, kịch bản và bản lời thoại theo người.
- `scripts/video/` — script tạo trace/render đã dùng.
- `trace_hooks.patch` — diff trace hook optional của 5 file thuật toán.

## Clip chính

- `video/clips/astar.mp4`
- `video/clips/theta.mp4`
- `video/clips/jps.mp4`
- `video/clips/aco.mp4`

## Kịch bản

- `video/LOI_THOAI_25_PHUT.md`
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

