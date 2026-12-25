# Phòng vẽ EP01 · Blender 4.3

Chạy từ gốc repo trong thư mục build riêng, không dùng file đang mở. Script dựng cảnh bắt đầu từ scene trống, ghi Stage.blend ở thư mục làm việc. Không cần API, tài sản tải ngoài hay file local của người khác.

```sh
mkdir -p build/studio
cd build/studio
blender -b --factory-startup --python-exit-code 1 -P ../../studio/stage.py
blender -b Stage.blend --python-exit-code 1 -P ../../studio/views.py
blender -b Stage.blend --python-exit-code 1 -P ../../studio/turn.py
```

- Hệ tọa độ mét, Z lên, nhân vật nhìn về −Y khi góc xoay bằng 0. Root Mia và Leo ở x = −0,36 / +0,36, y = 0,43. Mặt bàn z = 0,55. Crayon đứng tại (0, −0,28, 0,562). Room, Desk và Crayon là các nhóm độc lập. Đây là mẫu dựng khối, chưa có da biến dạng hay đồng bộ khẩu hình.
- 12 camera 01_Hero, 02_Window, 03_Door, 04_Reading, 05_Art, 06_Library, 07_Top, 08_Crayon, 09_Mia, 10_Leo, 11_Back, 12_Profile. turn.py tạo tám góc cho mỗi bạn, tách khỏi cảnh, không lưu đè.
- Điều khiển bằng Euler cục bộ. Thay X bằng Mia hoặc Leo, S bằng L hoặc R. X.Torso → X.Head → X.S.Eye, X.S.Lid, X.S.Brow, X.S.Pupil, X.Smile (Pupil nằm trong Eye). X.Torso → X.S.Shoulder → X.S.Elbow → X.S.Wrist. X → X.S.Hip → X.S.Knee → X.S.Ankle. Eye dạng nhóm, Lid là đường nhắm mắt ẩn bằng scale 0. L/R theo cơ thể.
- 20 fps, frame 1–740 tính cả hai đầu. 361–500 dành cho 140 hình insert có sẵn trong episodes/EP01, giữ im thoại và đặt một marker đầu đoạn, tiếp cảnh từ 501. Không chèn cả hai scene chồng lên nhau.
- [Claude #2](https://github.com/Qyroven/short-ytb/issues/2) chỉ làm acting. [Antigravity #3](https://github.com/Qyroven/short-ytb/issues/3) chỉ làm camera và ánh sáng. Mỗi bên giữ nhánh riêng, module apply(scene) không thay đổi scene khi import. Dùng tên object, không dựa vào thứ tự sinh mesh. Codex sở hữu studio và tích hợp. Không tự merge.
- Đọc yêu cầu của chủ repo trong Issue, kiểm tra bình luận và PR hiện có trước khi nhận. Nếu đã có người đang làm hoặc PR và không có yêu cầu mới thì dừng. Khi xong, bàn giao kèm kết quả kiểm tra. Không commit ảnh render, video, .blend, thông tin đăng nhập hay dữ liệu cá nhân.
