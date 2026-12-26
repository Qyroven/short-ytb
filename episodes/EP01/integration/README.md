# Kiểm tra timeline EP01

Chạy từ gốc repo với Python 3, không cần gói bên ngoài.

```sh
python3 -m unittest discover -s episodes/EP01/integration -v
blender -b build/studio/Stage.blend --python-exit-code 1 -P episodes/EP01/integration/check_stage.py
python3 episodes/EP01/integration/timeline.py path/to/shots.json path/to/cues.json
```

Tạo Stage.blend theo studio/README.md. Lệnh Blender đọc camera từ cảnh thật, dùng các mốc thử, không import mã của agent khác. Lệnh Python cuối trả lỗi khác 0 nếu dữ liệu không hợp lệ. Khi gọi validate trong Blender, truyền thêm tập tên camera hợp lệ để bắt tên sai.

## Dữ liệu trung gian của Codex

Dùng mảng JSON hoặc object chứa shots hay cues. Nếu có fps và frame_end thì phải là 20 và 740. Các mốc tính cả hai đầu, dùng start/end hoặc start_frame/end_frame. Đây là ví dụ kiểm thử. Đã có adapter riêng cho dữ liệu camera của PR #5. Còn chờ dữ liệu thoại #2.

```json
{"shots":[{"start":1,"end":360,"camera":"01_Hero"},{"start":361,"end":500,"kind":"insert"},{"start":501,"end":740,"camera":"09_Mia"}]}
```

```json
{"cues":[{"start":340,"end":360,"kind":"dialogue"},{"start":361,"end":500,"kind":"sfx"},{"start":501,"end":520,"kind":"action"}]}
```

Thiếu kind trên cue được hiểu là thoại. Không cho lời thoại lấn vùng insert. Kiểm tra lịch, không phân tích âm thanh, nội dung thoại hay va chạm trong cảnh. Không yêu cầu agent khác đổi schema.


## Chuyển dữ liệu camera

Chạy từ gốc repo. Adapter đọc JSON theo cấu trúc ở [PR #5](https://github.com/Qyroven/short-ytb/pull/5), không import module Blender. Camera của marker insert chỉ để tham chiếu. Adapter bỏ tên này khỏi bản dựng và giữ mốc thật để timeline kiểm tra. Không dùng kết quả chuyển đổi thay cho bước kiểm tra timeline.

```sh
mkdir -p build/ep01
python3 episodes/EP01/integration/camera_adapter.py episodes/EP01/camera/shots.json > build/ep01/edit.json
python3 episodes/EP01/integration/timeline.py build/ep01/edit.json path/to/normalized-cues.json
```

Chờ camera vào main mới có đường dẫn đầu vào trên. Thay đường dẫn cues bằng dữ liệu đã chuẩn hóa theo ví dụ. Chưa xác minh định dạng thoại thật.

## Ghép hình và hiệu ứng âm thanh

Cần Python 3, FFmpeg có libx264, AAC và ffprobe. Dùng [hướng dẫn Bút Trắng](../README.md) tạo frames/ và foley.wav. Thư mục stage/ chứa ảnh PNG của cảnh phòng vẽ, giữ số thứ tự toàn tập 0001–0360 và 0501–0740. Có thể bỏ qua render 361–500. Nếu các hình này tồn tại trong stage/ thì công cụ cũng không đọc chúng. Kiểm tra timeline trước khi ghép.

```sh
python3 episodes/EP01/integration/assemble.py build/ep01/stage build/ep01/frames build/ep01/foley.wav build/ep01/edit.mp4
```

- Insert dùng đúng 0001–0140, cùng tỷ lệ khung hình với Stage. Công cụ đổi kích thước insert theo Stage và yêu cầu hai chiều Stage là số chẵn. Hình 0001 vào frame 361, hình 0140 vào 500, tiếp tục từ 501.
- WAV mono PCM16 48 kHz dài đúng 7 giây. Hiệu ứng bắt đầu ở giây 18. Chưa phối giọng hoặc nhạc. Chỉ dùng nguồn đã kiểm tra không có lời thoại.
- Dùng thư mục đầu ra có sẵn hỗ trợ hard link. Tạo ba dãy tạm bằng liên kết cứng hoặc sao chép nếu khác ổ. Chỉ xuất tên MP4 mới sau khi ffprobe đếm đủ 740 hình, đúng 20 fps và cả hai luồng dài 37 giây. Không ghi đè.
- Kiểm thử riêng trong thư mục integration bằng `python3 -m unittest -v test_assemble test_camera_adapter`. Bài kiểm thử giải mã MP4 cần FFmpeg và ffprobe, chạy cả hai trường hợp có và không có ảnh Stage ở vùng insert. Kiểm tra màu từng frame và vị trí hai xung thử ở đầu và cuối đoạn âm thanh.

### Bàn giao 26/12/2026

Codex đã thử trên Blender 4.3.2 và FFmpeg 7.1.6 với Stage dựng từ main 83b8a0c. Kiểm tra tên khớp hai bên của Mia/Leo và ba đèn Area. Để thử đường ghép khi chưa có acting và camera trên main, render hai ảnh tĩnh thử ở 360 (08_Crayon) và 501 (01_Hero), lặp tương ứng 360 và 240 lần, dùng 140 PNG Bút Trắng gốc cùng foley.wav. Kết quả 960×540 đạt 740 hình, 37 giây. Đối chiếu ảnh giải mã tại 360/361/500/501 với nguồn và kiểm tra vị trí âm thanh. Đây là kiểm tra kỹ thuật. Còn thiếu diễn xuất, các góc máy động và thoại của tập. Không đưa đầu ra vào Git.

## Đạo cụ hai bên đoạn Bút Trắng

Dùng Blender 4.3.2. Từ gốc repo, tạo Stage.blend theo studio/README.md và dựng lại EP01.blend cùng toàn bộ 140 hình theo episodes/EP01/README.md để có chấm sáp. Sau đó chạy trong build/studio với tên PaperStage.blend còn trống.

```sh
cd build/studio
blender -b ../ep01/EP01.blend --disable-autoexec --python-exit-code 1 -P ../../episodes/EP01/integration/check_paper_props.py
blender -b Stage.blend --disable-autoexec --python-exit-code 1 -P ../../episodes/EP01/integration/check_paper_props.py
blender -b Stage.blend --disable-autoexec --python-exit-code 1 -P ../../episodes/EP01/integration/paper_props.py
```

PaperStage.blend là bản trung gian. Để nâng giấy và tránh nét sáp xuyên tờ xanh, tiếp tục với LiftStage.blend bên dưới trước khi ghép diễn xuất. Nếu dựng trong bộ nhớ, gọi một lần `paper_props.apply(scene, dot_frame=254)` trên Stage mới, sau đó gọi paper_lift.apply(scene). Không chạy lại paper_props trên bản đã có đạo cụ. Hàm từ chối ghi đè hoạt ảnh NightPaper có sẵn. Các mốc sau là đề xuất dựng thử trên nhánh Codex. Đơn vị mét theo tọa độ thế giới khi Desk ở gốc.

| Frame | Đạo cụ và điểm cần khớp |
|---|---|
| 1–80 | Giấy trắng lộ ra. Bút và nét vẽ đang hình thành thuộc bước diễn xuất. |
| 81 | Nét sáp nổi mờ gắn với WhitePaper. |
| 231–280 | Tâm chấm trên giấy xanh ở (0,089, −0,186, 0,5625). Mặc định hiện tại 254, đổi dot_frame theo mốc chạm thật. |
| 360 | Đề xuất chân Bút ở (−0,130, −0,305, 0,5555) theo hình đầu insert. Tờ xanh ở mép phải. |
| 361–500 | Dùng riêng 140 hình insert. Không render phòng vẽ hay chèn key của đạo cụ ở đây. |
| 501 | Tâm NightPaper ở (0, −0,28, 0,559). Ngôi sao, năm đỉnh tròn và chín đốm sáng theo hình cuối insert. Chân Bút dự kiến ở (0,212, −0,28, 0,5615). |
| 511–570 | Giấy xanh lùi rồi trượt trái để tránh bút chì. Nếu Bút đứng trên giấy, giữ chân ở tọa độ cục bộ (0,212, 0, 0,0025) của NightPaper. Đến 570 chân ở (−0,080, −0,160, 0,5615). |
| 575–740 | Hai sao cạnh nhau, mép phải của giấy trắng lộ ra. Sắc độ bóng của nét trắng thay đổi để mô phỏng ánh sáng xiên, màu sáp gốc giữ nguyên. |

Kiểm thử lấy mẫu cả 600 frame phòng vẽ, kiểm tra trạng thái hiện/ẩn, hộp bao tờ xanh với đạo cụ tĩnh dưới Desk và điểm neo của nét vẽ. Bài thử insert kiểm tra chấm theo giấy ở 140 frame, vị trí Bút hai đầu và đường sao. Dùng khung hình đầu/cuối để đối chiếu tỷ lệ 1:10 trên mặt giấy, không giả định hai camera trùng nhau.

Cần duyệt lại với diễn xuất thực. Module không chỉnh Crayon, tay, góc nghiêng giấy trắng, camera hay thoại. Kiểm tra va chạm khi nhấc giấy, hướng nhìn, độ rõ của hai ngôi sao trong góc máy thật và vị trí Bút ở cả hai điểm cắt. Không tái sử dụng ảnh cũ chỉ vì số frame khớp.

## Nâng mép giấy trắng và đo ngòi Bút

Dùng Blender 4.3.2 trong build/studio sau khi tạo PaperStage.blend ở bước trên. Tên LiftStage.blend phải còn trống. Dùng LiftStage.blend làm đầu vào cho diễn xuất và camera khi các module đã sẵn sàng.

```sh
blender -b PaperStage.blend --disable-autoexec --python-exit-code 1 -P ../../episodes/EP01/integration/paper_lift.py
blender -b LiftStage.blend --disable-autoexec --python-exit-code 1 -P ../../episodes/EP01/integration/check_paper_lift.py
```

Bài thử thứ hai đọc lại bản sao đã lưu. Nó kiểm tra giao mặt tam giác của hai tờ và hai nét sáp trên tờ trắng với giấy xanh trong 600 frame phòng vẽ, đo khoảng cách tới mặt bàn và điểm nắm. Bốn tư thế thử của Bút chỉ được đặt trong bộ nhớ. Bài thử không ghi đè diễn xuất.

### Mép giấy

WhitePaper và NightPaper chỉ cách nhau 1 mm theo chiều cao. Nét sáp hình ống ban đầu xuyên qua tờ xanh khi hai tờ chồng lên nhau. Bước nâng giấy giảm độ nổi của nét và bóng theo Z, giữ nguyên chiều rộng trên mặt giấy. Đường gập ở x = 0,054 m trong hệ Desk. Chỉ phần bên phải đường này đi theo EP01.PaperHinge. Không xoay cả WhitePaper vì phần còn lại vẫn nằm dưới NightPaper.

Lịch đề xuất cho Leo dựa trên đường trượt hiện tại. EP01.PaperGrip là điểm tham chiếu cho tay. Đọc matrix_world.translation của nó sau scene.frame_set ở từng frame. Không tự động di chuyển tay hoặc gắn cổ tay vào mặt giấy.

| Frame | Góc nâng | Điểm nắm thế giới (m) |
|---|---:|---|
| 565 | 0° | (0,2321, −0,0291, 0,5555) |
| 570 | 6° | (0,2308, −0,0291, 0,5741) |
| 575–594 | 12° | (0,2277, −0,0291, 0,5925) |
| 612 | 0° | (0,2321, −0,0291, 0,5555) |

Nếu thay vị trí đạo cụ, hình học hay nhịp trượt, cần tính lại đường gập và kiểm tra lại. Đây là mô hình gập cứng có một trục. Chưa kiểm tra va chạm ngón tay hay lực uốn của giấy.

### Ngòi Bút

Trong Blender, thêm episodes/EP01/integration vào sys.path và gọi ở frame cần kiểm tra.

```python
from tip_contact import measure
scene.frame_set(254)
hit = measure(scene)
print(hit.gap_mm, hit.miss_mm, hit.tilt_deg, hit.correction_world)
```

Công cụ chỉ đọc. gap_mm dương là còn hở, âm là xuyên mặt giấy. miss_mm là độ lệch ngang so với tâm chấm. correction_world là lượng tịnh tiến theo tọa độ thế giới, đơn vị mét, với hướng Bút hiện tại. Công cụ đo bề mặt ngòi sau bevel trên rig cao 184 mm và từ chối tư thế thân chạm trước ngòi.

Mặt NightPaper ở z = 0,5615 m, thấp hơn tâm khối sáp 1 mm. Với Bút lật thẳng xuống ở 254, gốc Crayon cần ở (0,089, −0,186, 0,7455) m. Nếu nghiêng thì đo lại theo vành ngòi. Cần duyệt chuyển động trước và sau khi chạm cùng thời điểm lộ chấm, tránh để Bút che chấm quá lâu.

## Render phòng vẽ theo đoạn

Chạy từ gốc repo trên Linux hoặc macOS với Blender 4.3.2 và Cycles CPU. Dùng bản lưu độc lập, không có liên kết thư viện, ảnh ngoài chưa đóng gói hoặc dải dựng trong Sequencer. LiftStage dùng để thử đạo cụ và đường ghép. Khi đã tích hợp camera và diễn xuất, thay bằng cảnh đã lưu mới và dùng thư mục đầu ra khác.

```sh
python3 -m unittest discover -s episodes/EP01/integration -p test_render_stage.py -v
render_stage() {
  blender --disable-autoexec -b build/studio/LiftStage.blend --python-exit-code 1 \
    -P episodes/EP01/integration/render_stage.py -- build/ep01/stage --width 192 --samples 1 "$@"
}
render_stage --start 359 --end 502
render_stage
render_stage --verify
```

- Lần đầu chỉ tạo 0359, 0360, 0501 và 0502. Hai đầu khoảng đều được tính. Lần sau dùng lại bốn ảnh, tạo thêm 596 ảnh. Chạy lại sau gián đoạn để bổ sung ảnh còn thiếu. Không tạo ảnh 361–500 trong stage. Dùng lệnh ghép ở trên sau khi xác minh cả 600 ảnh.
- Giữ tệp ẩn `.ep01.json` cùng các PNG. Mỗi ảnh được ghi tạm, kiểm tra đầu và cuối PNG, lưu SHA-256 rồi đổi tên. Mỗi thư mục chỉ cho một tiến trình ghi. Không dùng chung thư mục giữa các máy hoặc cấu hình khác nhau. Công cụ so sánh tệp Blender, mã render, tên cảnh, phiên bản và mã build Blender nếu có, kích thước và số mẫu. Bản Blender thử nghiệm báo mã build Unknown.
- `--verify` chỉ đối chiếu tệp và mã băm trong khoảng đã chọn. Không kiểm tra nội dung diễn xuất hay giải mã điểm ảnh. Nếu ảnh đã ghi bị đổi, kiểm tra nguyên nhân rồi dùng ví dụ `render_stage --start 360 --end 360 --repair` để thay ảnh hỏng. Ảnh PNG ngoài danh sách vẫn bị từ chối.
- Khung hình 16:9, chiều rộng chia hết cho 32. Mặc định 960×540 và 8 mẫu. Các lệnh trên giảm xuống 192×108 và 1 mẫu để kiểm tra luồng dữ liệu. Ảnh nhiễu mạnh, chưa dùng để duyệt chất lượng.

### Kết quả chạy thử trên LiftStage

Blender 4.3.2 dùng lại dữ liệu Cycles giữa các frame. Đo trong vòng xử lý, chưa tính thời gian mở Blender. Bốn ảnh đầu mất 2,402 giây, 596 ảnh còn lại mất 192,481 giây, xác minh toàn bộ mất 0,138 giây. Trên bản sao, cắt ảnh 0360 xuống 256 byte, phát hiện lỗi, dựng lại đúng một ảnh rồi xác minh thành công.

Thử ghép độc lập bằng FFmpeg 7.1.6 với 140 PNG Bút Trắng có chấm sáp và Foley từ giây 18. ffprobe đếm 740 hình H.264 ở 20 fps, hình và AAC đều dài 37 giây. So sánh cả 740 hình giải mã với nguồn thu nhỏ 64×36, sai số tuyệt đối trung bình lớn nhất trên một hình là 4,89 trên thang 255. Tương quan âm thanh giải mã với WAV trong giây 18–25 là 0,99468. Phép đo này không đảm bảo phân biệt được hai frame gần giống nhau. Cảnh dùng 01_Hero cố định, có chuyển động giấy, chưa có diễn xuất hoặc thoại. Không chạy module từ PR của agent khác.

## Dáng miệng thử trên Stage

[Hướng dẫn diễn xuất cho Claude](acting-review.md) tách biệt với mã này. Không yêu cầu acting/ phụ thuộc nhánh Codex. Chỉ cài trên bản sao sạch nếu đã xác nhận không có hệ khẩu hình khác. Module giữ nguyên đối tượng Smile cũ nhưng ẩn nó. Từ chối nếu có hoạt ảnh trên Smile hoặc đã cài Mouth. Không tự phát hiện hệ miệng khác tên. Chưa có đồng bộ âm vị, biến dạng má hoặc điều khiển miệng Bút.

Từ gốc repo sau khi tạo Stage.blend, chạy Blender 4.3.2 trong thư mục đầu ra mới. Không chạy bộ kiểm thử trên cảnh diễn xuất vì nó tạo khóa thử trong bộ nhớ.

```sh
mkdir -p build/mouth
cd build/mouth
blender --disable-autoexec -b ../studio/Stage.blend --python-exit-code 1 -P ../../episodes/EP01/integration/check_mouth.py
blender --disable-autoexec -b ../studio/Stage.blend --python-exit-code 1 -P ../../episodes/EP01/integration/render_mouth.py
ffmpeg -n -i Leo-Oh.png -vf "format=yuv444p,nlmeans=s=9:p=5:r=9,format=rgb24" Leo-Oh-review.png
```

Ví dụ riêng trong Blender sau khi thêm thư mục integration vào sys.path. Cài một lần trước khi đặt khóa. Rest là hình cơ sở. Các dáng khác là shape key tương đối, chuyển tuyến tính. Đặt lại cùng dáng ở cuối mỗi đoạn giữ. Hàm chặn khóa tại 361–500, không ngăn nội suy qua đoạn bị thay bằng insert.

```python
import mouth
obj = mouth.install(scene, "Leo")
mouth.pose(obj, "Rest", 1)
mouth.pose(obj, "Oh", 6)
mouth.pose(obj, "Oh", 12)
mouth.pose(obj, "Smile", 18)
```

Kiểm tra mỗi cặp dáng có hướng ở 5 thời điểm. Đo tọa độ, pháp tuyến, diện tích, đỉnh và tâm mặt so với ellipsoid đầu trong Stage. Đây là kiểm tra hình học lấy mẫu. Duyệt thêm môi dưới góc xiên và khi nhân vật quay đầu. Sáu ảnh tĩnh 512×288 dùng camera gốc 09_Mia và 10_Leo, Cycles CPU 24 mẫu. Bộ lọc FFmpeg chỉ dùng xem thử từng ảnh, chưa kiểm chứng độ ổn định trên chuỗi hình.

## Lọc nhiễu cho bản xem thử

Tùy chọn riêng cho 600 ảnh phòng vẽ đã xác minh, không đổi mặc định render hay ghép. Chạy từ gốc repo. Dùng FFmpeg có median và bilateral. Đầu ra phải là thư mục mới. Nếu dừng giữa chừng, bỏ qua thư mục dang dở, chạy lại sang thư mục khác. Giữ bản gốc cùng manifest để kiểm tra chi tiết.

```sh
tools=episodes/EP01/integration
python3 -m unittest discover -s "$tools" -p test_preview_filter.py -v
python3 "$tools/preview_filter.py" build/ep01/stage build/ep01/preview combined
```

Trong lệnh ghép, chỉ thay đối số thư mục stage bằng build/ep01/preview và chọn tên MP4 mới. Dùng nguồn insert và âm thanh cũ. Công cụ đọc riêng 1–360 và 501–740 qua image2pipe để FFmpeg không dò 0361 trong stage. Lọc riêng từng ảnh RGB, không trộn thời gian giữa các frame. Chế độ combined dùng median 3×3 rồi bilateral. Có thể thử riêng median hoặc bilateral. Không dùng thư mục đã lọc để tiếp tục render.

### Đo lại trên Stage gốc

Dùng Stage.blend từ studio/stage.py của main 83b8a0c, không marker, không diễn xuất. Đo bằng Blender 4.3.2 Cycles CPU, FFmpeg 7.1.6. Bản Blender thử không có tùy chọn OpenImageDenoise trong Cycles. Chỉ bước so sánh CSV cần NumPy và Pillow ngoài Python.

```sh
tools=episodes/EP01/integration
blender --disable-autoexec -b build/studio/Stage.blend --python-exit-code 1 \
  -P "$tools/sample_views.py" -- build/views
python3 "$tools/compare_views.py" build/views > build/quality.csv
```

20 ảnh 320×180 trên 01_Hero, 08_Crayon, 09_Mia, 10_Leo. Trung bình đều bốn góc, seed 7 so với 64 mẫu seed 101 độc lập. MAE tính theo kênh RGB 8 bit sau biến đổi màu, càng nhỏ càng gần tham chiếu. Cột biên chỉ lấy các pixel có ít nhất một kênh lệch ≥48 so với hàng xóm ngang hoặc dọc trên ảnh tham chiếu. Thời gian trung vị từ samples.json tính cả ghi PNG và tất cả seed cùng số mẫu, chưa tính lọc.

| Mẫu | Giây/ảnh | MAE gốc | MAE combined | MAE biên gốc | MAE biên combined |
|---|---:|---:|---:|---:|---:|
| 1 | 1,04 | 51,44 | 25,08 | 63,95 | 43,05 |
| 4 | 1,39 | 20,72 | 9,03 | 30,79 | 17,92 |
| 8 | 2,77 | 14,02 | 7,18 | 21,29 | 15,23 |

Ở 4 mẫu, MAE giữa seed 7 và 19 trên cùng cảnh tĩnh giảm từ 27,96 xuống 8,38. Đây là độ nhạy với nhiễu ở ảnh tĩnh. Chưa đo nhấp nháy trên chuyển động. Ảnh 64 mẫu vẫn có nhiễu. Có thể thử 4 mẫu combined để duyệt nhịp, nhưng tóc và nét nhỏ bị mềm. Duyệt chấm sáp, mắt và môi trên ảnh gốc nhiều mẫu. Cần đo lại khi đổi kích thước, ánh sáng hoặc máy.

Ngày 26/12/2026, 5 kiểm thử đạt. Lặp bốn ảnh 4 mẫu seed 7 thành 600 PNG thử, lọc mất 14,47 giây. Giải mã 600/600 ảnh trùng từng pixel với kết quả lọc trực tiếp bốn ảnh bằng rawvideo, kể cả hai bên insert. Không phải 600 tư thế khác nhau.

## Kiểm tra nhịp và điểm cắt sau khi ghép

Dùng Python 3 có NumPy, Pillow, FFmpeg và ffprobe. Truyền đúng thư mục PNG đã dùng để ghép, kể cả khi dùng bản đã lọc. Ví dụ từ gốc repo, đổi tên đầu ra cho khớp với lệnh ghép của bạn.

```sh
tools=episodes/EP01/integration
python3 -m unittest discover -s "$tools" -p test_audit_edit.py -v
python3 "$tools/audit_edit.py" build/ep01/edit.mp4 build/ep01/stage build/ep01/frames --foley build/ep01/foley.wav
```

- Đòi hai luồng bắt đầu tại 0 và dài 37 giây, audio 48 kHz. Kiểm tra từng PTS video với phân số chính xác (n−1)/20. Giải mã không bù hình. Đối chiếu 740 hình với PNG phòng vẽ đánh số toàn cục và insert đánh số cục bộ 1–140. Báo riêng sai số RGB ở 360/361 và 500/501.
- So sánh sau khi thu nhỏ 96×54. Ngưỡng thử --tolerance 6 trên thang 0–255 có thể cần hiệu chỉnh theo bộ mã hóa và cách đổi màu. Sai số nhỏ không đảm bảo nhận ra hai ảnh gần giống hoặc mất chấm sáp nhỏ. Các cặp hình có sai khác trung bình dưới 1 được đếm để xem lại, bỏ qua hai điểm cắt. Không tự kết luận tư thế giữ yên là lỗi.
- Chỉ dùng --foley với bản ghép riêng hiệu ứng. So sánh với WAV mono PCM16 48 kHz dài 7 giây, tìm độ trễ trong phạm vi ±1 giây quanh giây 18. Chấp nhận lệch tối đa 48 mẫu và tương quan tại giây 18 từ 0,80. Với bản có thoại bỏ tùy chọn này. Không phát hiện lời nói hay kiểm chứng đồng bộ môi.
- Ngày 26/12/2026, 7 kiểm thử đạt. Thử độc lập với Blender 4.3.2 trên main 83b8a0c và FFmpeg 7.1.6. Ghép 140 ảnh insert mới 192×108 với 600 hình thử từ 4 góc Stage tĩnh lặp, H.264 CRF 16 và Foley AAC. Đủ 740 PTS, MAE tối đa 4,5051. Lần lượt ở bốn hình biên là 4,1350 / 1,8731 / 3,2360 / 4,3123. Foley lệch 0 mẫu, tương quan 0,99468. Hai bản lỗi riêng bị từ chối đúng khi lặp hình trước tại 361 và 501, hoặc khi trễ tiếng 2.400 mẫu. Chưa kiểm tra liên tục tư thế hoặc góc máy giữa các cảnh thật.

## Đo chuyển động trên Stage

Dùng Blender 4.3.2 từ gốc repo. Đối với phép thử tạo lỗi, chỉ dùng Stage tĩnh dựng mới trong thư mục riêng. Lệnh fixture thêm key và camera marker trong bộ nhớ, không lưu file. Đổi đường dẫn Stage ở lệnh cuối sang cảnh tích hợp đã kiểm tra khi có diễn xuất và camera.

```sh
tools=episodes/EP01/integration
python3 -m unittest discover -s "$tools" -p test_audit_motion.py -v
blender -b build/studio/Stage.blend --python-exit-code 1 -P "$tools/fixture_motion.py"
blender -b build/studio/Stage.blend --python-exit-code 1 -P "$tools/audit_motion.py"
```

Tìm dòng EP01_MOTION trong stdout. Công cụ đọc transform đã được Blender đánh giá tại 600 frame của Stage, bỏ riêng 361–500. Theo dõi gốc Crayon, đầu, hai đồng tử, hai cổ tay và hai cổ chân mỗi bé. Không cần thêm dữ liệu từ module diễn xuất.

- Với ba vị trí liên tiếp, đo độ lớn của p[t+1] − 2p[t] + p[t−1]. Mỗi mục trả số bộ ba hợp lệ, RMS và tối đa năm đỉnh khác 0 theo frame giữa. Không nối qua insert. Tọa độ thế giới vẫn đo qua cú cắt để phát hiện đổi tư thế. Hình chiếu theo pixel bỏ bộ ba qua marker camera, đổi camera hoặc có điểm ngoài khung hay khoảng cắt gần/xa. RMS null là thiếu mẫu.
- Kiểm tra lại quanh đỉnh ở tốc độ thường. Nếu chỉ số pixel cao mà tọa độ thế giới ổn định, kiểm tra chuyển động máy và tiêu cự. Kiểm tra cả key và nhịp diễn nếu cả hai cùng cao. Không dùng một ngưỡng chung để loại cú nhảy hoặc tiếp đất có chủ ý. Phép chiếu chưa xét che khuất, crop hay hậu kỳ. Không đo xoay tại chỗ nếu tâm theo dõi đứng yên.
- Ngày 26/12/2026, main 83b8a0c ở 960×540 cho RMS bằng 0 với các track đủ mẫu. Fixture dịch cổ tay trái Leo 0,04 đơn vị trong một frame, đổi camera tại 150 và thêm dịch chuyển riêng trong insert. Đỉnh đúng frame 100 ở cả hai hệ (0,0800 đơn vị/frame² và 37,77 px/frame²). Cổ tay có 596 bộ ba thế giới và 594 bộ ba chiếu. Đây là phép thử chẩn đoán trên Stage tĩnh và chuyển động giả lập.

## Ghép thoại vào bản thử

Chạy sau khi kiểm tra edit.mp4 và Foley gốc. Dùng Python 3, FFmpeg và ffprobe. Lệnh này giữ nguyên hình H.264 và **thay toàn bộ âm thanh** bằng Foley gốc ở giây 18 cùng các câu thoại được liệt kê. Không dùng với bản đã mix nhạc hay hiệu ứng khác cần giữ. Ví dụ dưới đây dùng hai khoảng thử ở biên, không phải mốc thoại đã duyệt. Chỉ dùng WAV cục bộ được phép sử dụng.

```sh
tools=episodes/EP01/integration
python3 -m unittest discover -s "$tools" -p test_dub_preview.py -v
python3 "$tools/dub_preview.py" build/ep01/edit.mp4 build/ep01/foley.wav build/ep01/review.mov \
  --line 351 360 build/ep01/before.wav --line 501 510 build/ep01/after.wav
```

- Mỗi --line gồm frame đầu, frame cuối tính cả hai và tệp WAV mono 48 kHz PCM16. Đây là đầu vào riêng của Codex, không quy định schema cho acting. Một frame tương ứng 2.400 mẫu. Clip phát từ đầu khoảng, được ngắn hơn khoảng. Từ chối clip im hoàn toàn, quá dài dù chỉ một mẫu, chồng tiếng gây tràn PCM16 hoặc khoảng thoại giao 361–500. Không tự kéo giãn hay cắt câu.
- Chọn tên mới đuôi .mov để nhận PCM và so từng mẫu sau giải mã. Vùng mẫu [864000, 1200000) giữ đúng 336.000 mẫu Foley. Đuôi .mp4 tạo bản xem AAC có nén mất dữ liệu, có thể lan âm rất ngắn ở biên. Cả hai kiểm tra 740 mốc PTS, thời lượng và định dạng. Không tự ghi đè tệp. Không nhận diện lời nói bên trong Foley, kiểm tra đủ câu, âm lượng cảm nhận hay khớp môi.
- 26/12/2026, Python 3.12.16 và FFmpeg 7.1.6. 8 kiểm thử đạt. Thử thêm trên bản 192×108 của lần kiểm tra nhịp với 4 góc Stage tĩnh lặp và insert main. Đặt 7 tín hiệu nhiễu thử dài 10 frame ở 1, 81, 181, 351, 501, 576 và 731. Cả hai tệp giữ nguyên byte luồng H.264 khi trích xuất. PCM trùng toàn bộ bản phối. Với AAC, đỉnh tương quan tròn của từng khoảng thử và Foley lệch 0 mẫu, tương quan Foley tại vị trí gốc 0,99557. Chưa thử bằng giọng thật.

## Kiểm tra khuỷu tay và đầu gối

Dùng sau khi dựng Stage và sau khi áp dụng diễn xuất đã duyệt. Kiểm tra trong không gian thân trên đối với tay và gốc nhân vật đối với chân. Góc máy và dịch chuyển toàn thân không làm thay đổi số đo. Từ gốc repo, thay đường dẫn tới bản dựng nếu cần.

```sh
D=episodes/EP01/integration
python3 -m unittest discover -s "$D" -p test_audit_joints.py
blender -b --disable-autoexec build/stage/Stage.blend --python-exit-code 1 -P "$D/audit_joints.py"
```

- Báo cáo EP01_JOINTS kiểm tra tám chuỗi khớp tại 1–360 và 501–740. Chiều dài chuẩn lấy từ pivot trong studio/stage.py. Sai lệch trên 1 mm làm lệnh thất bại. Đây là ngưỡng thử cho rig cứng, cần xem lại nếu chủ động co giãn hoặc đổi tỷ lệ rig.
- Với mỗi chuỗi, bend_steps xếp hạng năm thay đổi lớn nhất của vector từ trung điểm hai đầu tới khớp giữa. Bỏ nhiễu dưới hoặc bằng 0,01 mm. to_frame là frame sau trong cặp. Kiểm tra hình ở cả hai phía kể cả khi cổ tay hoặc mắt cá đứng yên. Có 598 cặp, không nối 360 với 501. Chuyển động nhanh có chủ ý cũng có thể hiện trong danh sách, không tự động kết luận lỗi.
- Thử bằng bản Stage gốc chưa có diễn xuất trong tiến trình Blender riêng. Thay audit_joints.py trong lệnh trên bằng fixture_joints.py. Fixture chỉ sửa trong RAM. Khuỷu trái Mia đảo tại 100 và trở lại ở 101, hai đầu giữ nguyên. Cẳng chân phải Leo dài thêm 20 mm ở 300. Xoay gốc và thay đổi trong insert không được báo nhầm.

## Kiểm tra vật che mắt

Từ gốc repo, dùng bản dựng Stage đã kiểm tra. Lệnh đầu chọn các mốc xem thử, bỏ cả phần từ `--` cuối dòng để quét 600 frame phòng vẽ. Lệnh thứ hai dùng riêng trên Stage gốc chưa diễn hoạt, thêm vật chắn trong bộ nhớ, không lưu cảnh.

```sh
D=episodes/EP01/integration
blender -b --disable-autoexec build/stage/Stage.blend --python-exit-code 1 -P "$D/audit_eyes.py" -- 1 360 501 740
blender -b --disable-autoexec build/stage/Stage.blend --python-exit-code 1 -P "$D/test_scene_eyes.py"
```

Đọc JSON sau EP01_EYES. Mỗi đồng tử có năm điểm thử gồm tâm và bốn điểm lệch 45% bán kính cục bộ. Dò tia từ mặt phẳng cắt gần của camera phối cảnh đến từng điểm trong cảnh đã cập nhật. Không nhận frame 361–500.

- eye đếm tia gặp đồng tử hoặc vật cùng nhóm mắt, gồm cả phản quang và lòng trắng. blocked ghi tên vật khác gặp trước. outside là điểm ngoài khung hoặc ngoài khoảng cắt. miss là tia không chạm vật.
- Chỉ xem các mắt cần thấy trong shot. So lại hình và cue chớp mắt trước khi kết luận. Cảnh quay sau lưng, nháy mắt và cận Bút có thể cố ý giấu mắt.
- Kết quả phản ánh hình học viewport, không xét vật liệu trong suốt, khác biệt hiển thị khi render, crop hậu kỳ hay mờ chuyển động. Không đo hướng nhìn và không đảm bảo toàn bộ mắt đều rõ.

## Đo tay xuyên mặt bàn

Chạy từ gốc repo với Stage.blend mới tạo theo hướng dẫn studio. Lệnh thứ hai tạo lỗi thử trong bộ nhớ ở một tiến trình riêng. Không lưu cảnh thử.

```sh
blender -b --disable-autoexec build/studio/Stage.blend --python-exit-code 1 -P episodes/EP01/integration/audit_desk.py
blender -b --disable-autoexec build/studio/Stage.blend --python-exit-code 1 -P episodes/EP01/integration/test_scene_desk.py
```

Sau khi ghép diễn xuất, thay đường dẫn ở lệnh đầu bằng bản phòng vẽ đã ghép. Công cụ lấy hình học Blender đã tính modifier và chuyển động tại 1–360, 501–740. Với mỗi nhóm Elbow và Wrist của hai bên Mia và Leo, báo đỉnh mesh con trực tiếp nằm sâu nhất trong khối mặt bàn nếu vượt 0,5 mm. JSON chứa frame, nhóm khớp, tên mesh và độ sâu theo mm. Tiến trình trả lỗi khi có vi phạm. Kiểm tra lại những hình này trước khi chỉnh vai và khuỷu.

Mặt bàn Studio phải là khối lồi kín có pháp tuyến hướng ra ngoài. Kiểm tra điểm trên lưới có thể bỏ sót giao cạnh giữa các đỉnh hoặc va chạm giữa hai hình. Không kiểm tra giấy, chân bàn hay độ bám tay. Ngưỡng chỉ phục vụ duyệt bản thử.

Blender 4.3.2 trên Stage gốc 83b8a0c không phát hiện vi phạm. Bài thử đặt ngón tay phải Leo xuyên 6 mm ở 100, 361 và 500. Báo cáo mặc định chỉ bắt hình 100. Quét trực tiếp hai mốc insert xác nhận lỗi thử thực sự có mặt. Bài thử cũng kiểm tra góc bo, khối nằm hoàn toàn bên trong và việc trả lại frame cùng subframe ban đầu.

## Đo tay Leo bám mép giấy

Dùng tệp thử riêng trên Stage gốc từ thư mục gốc repo. Tiến trình thử tạo tấm nghiêng độc lập và tạm gắn tay vào tấm trong bộ nhớ để có chuyển động chuẩn. Không lưu lại cảnh này.

```sh
blender -b -t 4 --disable-autoexec build/studio/Stage.blend --python-exit-code 1 -P episodes/EP01/integration/test_scene_grip.py
```

Sau khi có diễn xuất trên bản có WhitePaper và EP01.PaperGrip, chạy lệnh dưới với đường dẫn đến cảnh đã ghép. Không dùng Stage tĩnh để kết luận tay đã nắm giấy.

```sh
blender -b --disable-autoexec "$SCENE" --python-exit-code 1 -P episodes/EP01/integration/audit_grip.py
```

Mặc định theo tay phải Leo từ 565 đến hết 612. Có thể gọi `scan(scene, wrist="Leo.R.Wrist", start=565, end=612)` với khoảng nắm thực tế sau khi chốt diễn xuất. Chạy riêng từng lần nắm nếu nhân vật chủ động thả hoặc đổi ngón. Không cần đổi dữ liệu của acting.

- Tại hình đầu, chọn bề mặt ngón gần marker nhất rồi theo cùng một điểm trong hệ tọa độ ngón. Đo trên lưới và biến đổi đã đánh giá từng hình. Nếu ban đầu tay chưa chạm hoặc marker lệch giấy, anchored là false và slip_mm là null. Kiểm tra lại thời điểm bắt đầu.
- Ngưỡng duyệt thử là 2 mm cho khoảng hở và độ xuyên, 3 mm cho độ trượt dọc mặt giấy, 0,5 mm cho khoảng cách marker tới tờ giấy. Khoảng cách âm khi marker nằm trong ngón. min_gap_mm xét cả năm ngón để phát hiện ngón khác xuyên điểm nắm. Có cờ lỗi thì in JSON rồi trả mã lỗi.
- Phép đo giả định năm ngón cứng, lồi, pháp tuyến hướng ra ngoài như Stage. Chỉ đo tại điểm nắm, không loại trừ giao nhau ở phần còn lại của giấy hoặc lòng bàn tay.

Trên Blender 4.3.2, 48 hình theo tấm nghiêng đạt. Bài thử bắt hở 8 mm tại 569, trượt 5 mm tại 571 dù khoảng hở chỉ 0,85 mm, xuyên khoảng 4,90 mm tại 573 và marker cách tấm 4 mm trong phép thử riêng. Chưa kiểm tra trên cảnh ghép thật.
