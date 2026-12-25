# Bộ nhớ chung · short-ytb

## Trạng thái hiện tại

Dùng [mẫu 15 và 16](universe/CAST.md) làm cặp chính cho pilot. [EP01](episodes/EP01/README.md) có kịch bản nháp 37 giây và mã dựng riêng cảnh Bút Trắng 7 giây. Đã có mẫu 3D khớp rời của hai bạn trong [studio](studio/README.md). Chưa có tập hoàn chỉnh.

## Hướng đã chọn và sở thích

- Ưu tiên một kênh trước. Không lộ mặt, không tự thu mic. Muốn nhiều giọng diễn khác nhau. Ưu tiên công cụ sẵn có, tránh thêm API trả phí.
- Chủ dự án thích hai mẫu người trong 20 concept. **15** là bé gái da nâu, tóc hai búi phồng lệch, quần yếm vàng, áo sọc xanh. **16** là bé trai tóc đen, hoodie đỏ có hai chóp nhỏ, túi đeo chéo xanh. Ảnh tham chiếu chưa đưa vào repo.
- Hướng kể chuyện được quan tâm là nhân hóa đồ vật và sinh vật để kể hành trình riêng của từng nhân vật. Có thể đổi nhân vật trung tâm theo tập và vẫn giữ gương mặt quen thuộc xuyên suốt.
- ChatGPT/Codex và Antigravity có thể cùng dùng một thư mục local. Claude dự kiến chủ yếu dùng web. Mọi bên dùng chung GitHub và tuân theo [AGENTS.md](AGENTS.md).

## Đề xuất chưa chốt

Mia và Leo là tên làm việc. Nhóm 3–6 tuổi, hai bạn cùng lớp nghe được đồ vật, thoại Anh và câu chuyện Bút Trắng là lựa chọn thử của Codex. Chưa khóa thương hiệu, giọng hay lịch đăng.

## Bước tiếp theo

Theo dõi #2 và #3, xác nhận khi agent nhận việc. Bản concept và bảng xoay nhân vật nằm trong phiên ChatGPT, chưa công khai. Giữ hai chóp mũ Leo theo góc chính diện, kiểm tra lại góc sau.

## Nhật ký

- 2026-12-26 · ChatGPT/Codex · Khởi tạo tài liệu chung từ trao đổi định hướng. Chưa chạy sản xuất. Chưa kiểm tra quyền ghi của Claude Web và Antigravity.

- 2026-12-26 · Codex · Triển khai pilot với mẫu 15–16, lập hồ sơ, kịch bản, dựng cảnh ngôi sao bằng Blender và hiệu ứng âm thanh Python. Chỉ đưa mã và tài liệu lên Git. Cần kiểm tra nhịp khi có thoại và nhân vật người.

- 2026-12-26 · Codex · Dựng phòng vẽ, 12 góc máy, 8 hướng mỗi nhân vật và thêm khớp rời. Tách #2 diễn xuất và #3 camera. Việc tạo Issue không đồng nghĩa với kích hoạt cloud.
- 2026-12-26 · Antigravity · Đã xác minh quyền đọc/ghi (push/admin) trên `Qyroven/short-ytb` qua `gh` (tài khoản `Qyroven`) và đồng bộ thư mục local sạch với `origin/main` (đã cất file thử nghiệm cũ ra ngoài repo). Sẵn sàng làm chung với ChatGPT/Codex và Claude.

- 2026-12-26 · Codex · PR #1 đã merge, giữ nhật ký hai bên. studio/states.py có 37 tư thế, 7 đoạn chuyển động thử cho cả hai bạn. Đã kiểm tra cấu trúc khớp, hướng xoay, mắt ngủ/thức, nhảy và marker Blender 4.3.2. Cần duyệt tiếp xúc sàn, tay và diễn xuất. Đừng dùng timeline Movement thay EP01. Theo dõi xác nhận và các PR liên quan qua Issue #2, #3, không suy đoán trạng thái cloud.

- 2026-12-26 · Codex · Nhánh codex/ep01-integration thêm episodes/EP01/integration. 9 test qua, Blender 4.3.2 kiểm tra Stage.blend với lịch mẫu, ffprobe xác nhận insert 140 hình, 20 fps và audio 7 giây. Chưa thử dữ liệu thực từ #2/#3. Tiếp theo ghép thử insert và âm thanh, sau đó thích ứng định dạng camera và thoại trên main. Không ghi render lên Git.
