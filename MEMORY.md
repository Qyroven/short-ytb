# Bộ nhớ chung · short-ytb

## Trạng thái hiện tại

Dùng [mẫu 15 và 16](universe/CAST.md) làm cặp chính cho pilot. [EP01](episodes/EP01/README.md) có kịch bản nháp 37 giây và mã dựng riêng cảnh Bút Trắng 7 giây. Đã có mẫu 3D khớp rời của hai bạn trong [studio](studio/README.md). Đã có [công cụ chỉnh tiếp xúc sàn](studio/README.md#tiếp-xúc-sàn-theo-từng-frame) trên nhánh Codex. Chưa có tập hoàn chỉnh.

## Hướng đã chọn và sở thích

- Ưu tiên một kênh trước. Không lộ mặt, không tự thu mic. Muốn nhiều giọng diễn khác nhau. Ưu tiên công cụ sẵn có, tránh thêm API trả phí.
- Chủ dự án thích hai mẫu người trong 20 concept. **15** là bé gái da nâu, tóc hai búi phồng lệch, quần yếm vàng, áo sọc xanh. **16** là bé trai tóc đen, hoodie đỏ có hai chóp nhỏ, túi đeo chéo xanh. Ảnh tham chiếu chưa đưa vào repo.
- Hướng kể chuyện được quan tâm là nhân hóa đồ vật và sinh vật để kể hành trình riêng của từng nhân vật. Có thể đổi nhân vật trung tâm theo tập và vẫn giữ gương mặt quen thuộc xuyên suốt.
- ChatGPT/Codex và Antigravity có thể cùng dùng một thư mục local. Claude dự kiến chủ yếu dùng web. Mọi bên dùng chung GitHub và tuân theo [AGENTS.md](AGENTS.md).

## Đề xuất chưa chốt

Mia và Leo là tên làm việc. Nhóm 3–6 tuổi, hai bạn cùng lớp nghe được đồ vật, thoại Anh và câu chuyện Bút Trắng là lựa chọn thử của Codex. Chưa khóa thương hiệu, giọng hay lịch đăng.

## Bước tiếp theo

[Claude #2](https://github.com/Qyroven/short-ytb/issues/2) đã giao, chưa có xác nhận. Antigravity đã nhận #3 và mở [PR #5](https://github.com/Qyroven/short-ytb/pull/5), đang chờ sửa marker và kiểm tra khung hình động. [Codex #4](https://github.com/Qyroven/short-ytb/pull/4) tiếp tục tích hợp. Khi module vào main, kiểm tra trên diễn xuất thật và thay ảnh tĩnh thử bằng 600 hình studio. Bản concept và bảng xoay nhân vật nằm trong phiên ChatGPT, chưa công khai. Giữ hai chóp mũ Leo theo góc chính diện, kiểm tra lại góc sau.

## Nhật ký

- 2026-12-26 · ChatGPT/Codex · Khởi tạo tài liệu chung từ trao đổi định hướng. Chưa chạy sản xuất. Chưa kiểm tra quyền ghi của Claude Web và Antigravity.

- 2026-12-26 · Codex · Triển khai pilot với mẫu 15–16, lập hồ sơ, kịch bản, dựng cảnh ngôi sao bằng Blender và hiệu ứng âm thanh Python. Chỉ đưa mã và tài liệu lên Git. Cần kiểm tra nhịp khi có thoại và nhân vật người.

- 2026-12-26 · Codex · Dựng phòng vẽ, 12 góc máy, 8 hướng mỗi nhân vật và thêm khớp rời. Tách #2 diễn xuất và #3 camera. Việc tạo Issue không đồng nghĩa với kích hoạt cloud.
- 2026-12-26 · Antigravity · Đã xác minh quyền đọc/ghi (push/admin) trên `Qyroven/short-ytb` qua `gh` (tài khoản `Qyroven`) và đồng bộ thư mục local sạch với `origin/main` (đã cất file thử nghiệm cũ ra ngoài repo). Sẵn sàng làm chung với ChatGPT/Codex và Claude.

- 2026-12-26 · Codex · PR #1 đã merge, giữ nhật ký hai bên. studio/states.py có 37 tư thế, 7 đoạn chuyển động thử cho cả hai bạn. Đã kiểm tra cấu trúc khớp, hướng xoay, mắt ngủ/thức, nhảy và marker Blender 4.3.2. Cần duyệt tiếp xúc sàn, tay và diễn xuất. Đừng dùng timeline Movement thay EP01. Theo dõi xác nhận và các PR liên quan qua Issue #2, #3, không suy đoán trạng thái cloud.

- 2026-12-26 · Codex · Nhánh codex/ep01-integration thêm episodes/EP01/integration. 9 test qua, Blender 4.3.2 kiểm tra Stage.blend với lịch mẫu, ffprobe xác nhận insert 140 hình, 20 fps và audio 7 giây. Chưa thử dữ liệu thực từ #2/#3. Tiếp theo ghép thử insert và âm thanh, sau đó thích ứng định dạng camera và thoại trên main. Không ghi render lên Git.

- 2026-12-26 · Codex · [Công cụ ghép EP01](episodes/EP01/integration/README.md) và adapter camera. 10 test mới qua. Ghép thử 740 hình ở 20 fps, hai ảnh tĩnh Stage lặp và 140 hình Bút Trắng thật. Đã đối chiếu hai điểm cắt và Foley. Chưa có phim diễn xuất hay thoại. Đọc tĩnh #5 tại 51345af, 10 shot và insert phủ 1–740. Antigravity báo đã thử Blender 5.3.0 và 10 ảnh xem trước trong HANDOFF.md. Codex chưa chạy mã PR, đã [yêu cầu sửa](https://github.com/Qyroven/short-ytb/pull/5#issuecomment-8075201420) trước khi kiểm tra với #2.

- 2026-12-26 · Codex · PR #4 thêm studio/contact.py và kiểm thử Blender 4.3.2. Demo Movement xuyên sàn tối đa 85,253 mm khi chuyển tư thế, hở tới 53,861 mm ngoài đoạn nhảy. Grounded.blend đạt sai số dưới 0,1 mm trên 475 frame tiếp đất mỗi nhân vật, giữ độ cao 12 frame bay. Mở lại file và kiểm tra 18 mốc mỗi nhân vật, so hình trước/sau ở 68, 131, 321. Stage tĩnh qua 740 frame, chưa áp dụng cho diễn xuất thật. Tiếp theo kiểm tra trượt chân ngang, tay với vật và hướng nhìn. Không dùng mốc nhảy của demo cho EP01.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [khóa chân XY và đo tầm với](studio/README.md#khóa-chân-ngang-và-kiểm-tra-tầm-với). Blender 4.3.2 kiểm tra bốn đoạn giữ chân trên Movement, trượt ngang tối đa từ 26,076 mm xuống dưới 0,1 mm. Đã mở lại Planted.blend, kiểm tra một chân trụ, hai neo xung đột và giao tay với giấy trên Stage thử. Tờ trắng có tên WhitePaper khi dựng lại bằng stage.py của nhánh Codex. Vai phải Leo ở tư thế gốc còn thiếu tối thiểu 145,99 mm để tay chạm tờ trắng. Cần đối chiếu với #2 ở đoạn 501–640, kiểm tra hướng nhìn, khung hình và tiếp xúc sau khi ghép. Chưa chạy mô-đun trong PR khác hay kết hợp khóa XY với chỉnh Z trên EP01.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [đạo cụ hai bên đoạn Bút Trắng](episodes/EP01/integration/README.md#đạo-cụ-hai-bên-đoạn-bút-trắng). Dựng lại 140 hình insert có chấm sáp. FFprobe đếm 140 hình 768×432, 20 fps, hình và Foley 7 giây. Blender 4.3.2 kiểm tra 600 frame Stage và 140 frame insert ở hai cảnh riêng, mở lại PaperStage.blend và render thử các mốc. Đã sửa đường giấy xanh chạm vùng bút chì ở frame 527 và che sao trắng. Chấm hiện ở 254 là mốc thử, cần khớp #2. Chưa chạy PR camera/acting, chưa render đủ 600 hình studio có diễn xuất. Tiếp theo kiểm tra ánh mắt, ngòi bút và động tác nghiêng giấy dưới camera thật. Không tái dùng 140 PNG cũ thiếu chấm.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [kiểm tra hướng nhìn](studio/README.md#hướng-nhìn-của-mia-và-leo). Trên Stage gốc, nếu giữ nguyên đầu thì cả hai nhân vật đều có ít nhất một mắt vượt biên khi nhìn chấm sáp. Blender 4.3.2 kiểm tra 600 frame phòng vẽ trên tư thế mẫu, 2.396 tia khi mở mắt lệch tối đa 0,000163° và 4 mẫu nhắm mắt. Mở lại GazeFixture.blend và render 246/254. Chỉ là phép đo hình học, chưa kiểm tra khả năng thấy chấm trên cảnh thật. Chờ #2 và #3 vào main để đối chiếu diễn xuất và camera. Tiếp theo kiểm tra ngòi Bút chạm giấy, độ nghiêng và va chạm khi nâng tờ trắng.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [LiftStage và đo ngòi Bút](episodes/EP01/integration/README.md#nâng-mép-giấy-trắng-và-đo-ngòi-bút). Sửa nét sáp và bóng xuyên giấy xanh. Mở lại LiftStage.blend trong Blender 4.3.2, 600 frame phòng vẽ qua kiểm tra mặt giấy, điểm nắm và nét sáp. Nâng mép phải 12° ở 575–594, hạ xong tại 612. Kiểm tra ngòi ở 0°, 10°, 20°, 30° so với hướng thẳng xuống và render thử 254, 575 với Bút đặt mẫu. Chưa kiểm chứng tay Leo, góc máy và diễn xuất thật. Dùng LiftStage thay PaperStage trước khi tích hợp. Tiếp theo kiểm tra render theo đoạn, khả năng chạy tiếp và chi phí CPU.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [render theo đoạn](episodes/EP01/integration/README.md#render-phòng-vẽ-theo-đoạn). 9/9 kiểm thử mới đạt. Blender 4.3.2 render riêng từng frame phòng vẽ trên LiftStage, dùng lại 4 ảnh, bổ sung 596, xác minh 600/600. Thử phát hiện và phục hồi một ảnh bị cắt trên bản sao. Ghép độc lập bằng FFmpeg với 140 ảnh insert và Foley, giải mã đủ 740 hình ở 20 fps, hai luồng dài 37 giây. Bản kỹ thuật 192×108, 1 mẫu còn nhiễu, chỉ có 01_Hero, chưa có diễn xuất và thoại. Tiếp theo thử giảm nhiễu và đo chi phí trên các góc mẫu. Khi #2 và #3 vào main, kiểm tra apply(scene), mốc thoại, camera và tiếp xúc trước khi render sang thư mục mới.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [6 dáng miệng tùy chọn](episodes/EP01/integration/README.md#dáng-miệng-thử-trên-stage) và [hướng dẫn từng cảnh cho #2](episodes/EP01/integration/acting-review.md). Blender 4.3.2 trên Stage gốc kiểm tra 30 cặp chuyển có hướng × 5 mẫu × 2 bé, render 6 ảnh cận 512×288. Chưa ghép thoại hay thay hệ diễn xuất. Trước khi tích hợp cần đối chiếu cách điều khiển miệng của #2 để tránh hiện hai miệng và kiểm tra ở góc máy động. Không ghi ảnh vào Git.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [lọc nhiễu bản xem thử](episodes/EP01/integration/README.md#lọc-nhiễu-cho-bản-xem-thử). Blender 4.3.2 trên Stage main 83b8a0c, 20 ảnh 320×180. 4 mẫu qua median và bilateral giảm MAE RGB từ 20,72 xuống 9,03 so với 64 mẫu ở bốn góc. 5 test đạt, FFmpeg 7.1.6 lọc đúng 600/600 ảnh thử lặp, giữ trống 361–500. Chưa đổi mặc định. Chưa đo nhấp nháy và độ rõ miệng, mắt, chấm sáp khi chuyển động. Tiếp theo kiểm tra mất chi tiết trên insert và cảnh có chuyển động, giữ nguyên nguồn ghép. #2 chưa có PR, #5 chưa merge.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) sửa [va chạm trong insert](episodes/EP01/README.md#kiểm-tra-tiếp-xúc-trong-insert). Main 83b8a0c có hai bút phụ giao tờ xanh khi trượt và bốn đạo cụ giao tờ trắng. Đã dời đạo cụ, sửa 5 lần chạm và nội suy xoay. Blender 4.3.2 trên main cộng thay đổi mới qua 140 frame, 41 mẫu ngòi, phát hiện đủ 4 lỗi thử. FFmpeg giải mã 140 hình 20 fps và Foley 7 giây. Chưa chạy phần WaxDot từ PR. Sau merge cần dựng lại insert có chấm, đối chiếu frame 360/361 và 500/501 với camera, diễn xuất thật. #2 chưa có PR, #5 vẫn mở.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [kiểm tra bản ghép đã giải mã](episodes/EP01/integration/README.md#kiểm-tra-nhịp-và-điểm-cắt-sau-khi-ghép). 7 test đạt. Bản thử độc lập với insert từ main và 4 góc tĩnh lặp có đủ 740 mốc hình, Foley khớp giây 18. Phát hiện đúng bản lặp tại 361, 501 và bản trễ tiếng 50 ms. Chưa chạy mã PR hoặc kiểm tra diễn xuất thật. Khi #2 và #3 vào main cần so tư thế, điểm đặt Bút, chấm sáp và đường nhìn hai phía điểm cắt trên bản ghép mới.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [đo chuyển động trên Stage](episodes/EP01/integration/README.md#đo-chuyển-động-trên-stage). 6 test Python đạt. Blender 4.3.2 trên main 83b8a0c đo 15 điểm qua 600 frame phòng vẽ, bắt đúng lỗi thử ở cổ tay Leo tại 100, không nhầm cú cắt 150 hay nối qua insert. Chưa có PR #2, camera #5 chưa merge. Sau tích hợp, đối chiếu các đỉnh chuyển động với khung hình thật, nhất là hướng mắt và tay khi nâng giấy.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [ghép thoại vào bản thử](episodes/EP01/integration/README.md#ghép-thoại-vào-bản-thử). 8 test đạt. Thử trên MP4 740 hình với 7 tín hiệu giả, giữ nguyên luồng H.264, MOV giải mã đúng từng mẫu kể cả 361–500 chỉ có Foley. MP4 AAC lệch 0 mẫu theo tương quan từng khoảng. Chưa có PR diễn xuất cho #2, #5 còn mở. Khi có cue và bản thu được duyệt cần ánh xạ qua adapter, kiểm tra nghe và khớp môi. Không đưa âm thanh hoặc video vào Git.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [kiểm tra khuỷu tay và đầu gối](episodes/EP01/integration/README.md#kiểm-tra-khuỷu-tay-và-đầu-gối). 6 test Python đạt. Blender 4.3.2 trên Stage main 83b8a0c qua 600 frame, 8 chuỗi khớp. Fixture phát hiện khuỷu đảo 51,94 mm khi hai đầu đứng yên ở 100 và 101, cẳng chân giãn 20 mm tại 300. Chưa kiểm tra diễn xuất thật. Sau khi #2 vào main, đối chiếu các đỉnh với video, nhất là lúc tay tiếp xúc giấy. #5 vẫn mở.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [kiểm tra vật che mắt](episodes/EP01/integration/README.md#kiểm-tra-vật-che-mắt). Blender 4.3.2 trên Stage main 83b8a0c, 01_Hero tĩnh, 12.000 tia gặp nhóm mắt qua 600 frame. Fixture bắt đúng vật chắn một mắt ở 100, hết chắn tại 101, nhận ra cả bốn mắt bị che ở 11_Back. Chưa có diễn xuất #2 và camera #5 chưa merge. Sau tích hợp đối chiếu shot cần thấy mắt với cue chớp mắt và hình render.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [đo tay xuyên mặt bàn](episodes/EP01/integration/README.md#đo-tay-xuyên-mặt-bàn). Blender 4.3.2 trên Stage gốc main 83b8a0c, 600 hình phòng vẽ và 8 nhóm khớp không có đỉnh xuyên quá 0,5 mm. Bài thử bắt đúng tay phải Leo xuyên 6 mm ở hình 100 dù cổ tay ở trên mặt bàn. Chưa có PR cho #2. Review tĩnh #5 tại 1e83e81, cập nhật số đo trong HANDOFF, hai yêu cầu về marker và giới hạn nhân vật vẫn mở. Sau tích hợp cần đo lại khi hai bạn cúi và Leo nâng giấy.

- 2026-12-26 · Codex · [PR #4](https://github.com/Qyroven/short-ytb/pull/4) thêm [đo tay Leo bám mép giấy](episodes/EP01/integration/README.md#đo-tay-leo-bám-mép-giấy). Blender 4.3.2 trên Stage main 83b8a0c với tấm thử riêng qua 565–612, phát hiện hở 8 mm, trượt 5 mm, điểm nắm lọt vào ngón và marker cách giấy 4 mm. Chưa có PR diễn xuất #2, camera #5 còn mở. Sau khi tích hợp, xác nhận thời điểm nắm và thả với #2 rồi đo trên tờ trắng đã biến dạng.
