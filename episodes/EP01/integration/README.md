# Kiểm tra timeline EP01

Chạy từ gốc repo với Python 3, không cần gói bên ngoài.

```sh
python3 -m unittest discover -s episodes/EP01/integration -v
blender -b build/studio/Stage.blend --python-exit-code 1 -P episodes/EP01/integration/check_stage.py
python3 episodes/EP01/integration/timeline.py path/to/shots.json path/to/cues.json
```

Tạo Stage.blend theo studio/README.md. Lệnh Blender đọc camera từ cảnh thật, dùng các mốc thử, không import mã của agent khác. Lệnh Python cuối trả lỗi khác 0 nếu dữ liệu không hợp lệ. Khi gọi validate trong Blender, truyền thêm tập tên camera hợp lệ để bắt tên sai.

## Dữ liệu trung gian của Codex

Dùng mảng JSON hoặc object chứa shots hay cues. Nếu có fps và frame_end thì phải là 20 và 740. Các mốc tính cả hai đầu, dùng start/end hoặc start_frame/end_frame. Đây là ví dụ kiểm thử. Chờ dữ liệu từ #2 và #3 để viết adapter phù hợp.

```json
{"shots":[{"start":1,"end":360,"camera":"01_Hero"},{"start":361,"end":500,"kind":"insert"},{"start":501,"end":740,"camera":"09_Mia"}]}
```

```json
{"cues":[{"start":340,"end":360,"kind":"dialogue"},{"start":361,"end":500,"kind":"sfx"},{"start":501,"end":520,"kind":"action"}]}
```

Thiếu kind trên cue được hiểu là thoại. Không cho lời thoại lấn vùng insert. Kiểm tra lịch, không phân tích âm thanh, nội dung thoại hay va chạm trong cảnh. Không yêu cầu agent khác đổi schema.
