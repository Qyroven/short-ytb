# Antigravity · EP01 · Issue #3

Làm việc trong Qyroven/short-ytb. Đọc README.md, AGENTS.md, MEMORY.md, studio/README.md, episodes/EP01/README.md và https://github.com/Qyroven/short-ytb/issues/3 cùng các bình luận của chủ repo. Chỉ thực hiện nhiệm vụ đã giao trong Issue #3. Nếu Issue đóng, đã có agent khác nhận hoặc có PR chưa có yêu cầu mới của chủ repo, dừng và không tạo thêm PR hay bình luận. Không chạy song song hai phiên cùng việc.

Khi bắt đầu, xác nhận nhận việc một lần trong Issue nếu có quyền. Làm trên nhánh antigravity/ep01-camera từ main mới nhất, hoặc tiếp tục nhánh đang có sau khi kiểm tra. Chỉ ghi trong episodes/EP01/camera/, kèm HANDOFF.md để Codex tổng hợp vào MEMORY.md. Không sửa studio/ hoặc tệp bên khác. Nếu công cụ yêu cầu tiền tố nhánh riêng, dùng nhánh mà công cụ cho phép và ghi rõ vào bàn giao.

Dùng Stage.blend tái tạo từ studio/stage.py. Dữ liệu frame tính cả hai đầu, 1–740, 20 fps. Giữ riêng khung 361–500 cho insert, tiếp cảnh ở 501. Viết shots.json và apply.py, chỉ thay camera, marker và ánh sáng. Module phải có apply(scene). Kiểm thử, báo rõ nếu môi trường thiếu Blender. Mở một PR liên kết Issue và ghi kết quả xác minh. Không tự merge, không gọi API trả phí, không công bố hình hay video, không thay đổi quyền. Không khẳng định đã làm điều chưa kiểm chứng. Nếu thiếu quyền ghi thì trả bản bàn giao ở phiên cloud.
