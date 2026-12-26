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

## Thư viện diễn hoạt · dùng Stage.blend gốc để làm EP01

Chạy trong build/studio sau bước tạo Stage.blend. Movement.blend là bản trình diễn 487 frame riêng trên nền trống. Không lưu đè bản dựng cảnh 740 frame.

```sh
blender -b Stage.blend --python-exit-code 1 -P ../../studio/teststage.py
blender -b Stage.blend --python-exit-code 1 -P ../../studio/showcase.py
blender -b Movement.blend --python-exit-code 1 -P ../../studio/check_motion.py
blender -b Movement.blend --python-exit-code 1 -P ../../studio/review.py
```

Trong Blender, thêm đường dẫn thư mục studio vào sys.path. Ví dụ khi áp dụng vào một cảnh riêng

```python
from states import pose, clip
clip("Mia", "hello", start=1, origin=(-.36,.43,0), heading=10)
pose("Leo", "listen", frame=12, origin=(.36,.43,0), heading=-10, tilt=-8)
```

Trước khi đặt một pose riêng trên timeline đã có chuyển động, gọi scene.frame_set(frame). Origin là neo chân theo mét, góc theo độ. Đặt pose thân trước khi chỉnh mắt và đầu. Mỗi pose ghi cả transform gốc. Chừa khoảng trống khi nằm hoặc xoay, tránh va bàn. Không ghi marker demo vào cảnh EP01.

| Marker demo | Bắt đầu | Mục tiêu |
|---|---:|---|
|turn|1|Xoay tròn, trả góc về 0 sau một vòng|
|rest|50|Hạ người, ngồi nghỉ, ngả, nằm ngửa, ngủ nghiêng, thức, ngồi, đứng, vươn vai|
|walk_in_place|290|Bước tại chỗ|
|run_in_place|319|Chạy tại chỗ|
|jump|340|Lấy đà, bật, tiếp đất|
|hello|379|Lắng nghe và giơ tay|
|discover|436|Nhìn xuống, với, ngạc nhiên, giơ tay mừng|

37 trạng thái trong POSES có thể kết hợp với góc nhìn, độ nghiêng, xoay gốc, tư thế tay, chân và độ khép mắt. lie_left và lie_right là tư thế riêng. Muốn thêm trạng thái, khai báo tham số trong POSES, thêm mốc trong CLIPS nếu cần và cập nhật kiểm thử. Chưa có IK, khóa chân, vật lý va chạm, cử động môi theo giọng hoặc mô phỏng hô hấp. Vị trí tiếp đất chỉ ước lượng trên các pose chính. Kiểm tra chuyển động trung gian và biến dạng từng cảnh.

## Bàn giao cloud

[Claude](../ops/claude.md) và [Antigravity](../ops/antigravity.md) là hai bản chỉ dẫn khi tạo tác vụ cloud bằng tài khoản của chủ dự án. File trong Git không kích hoạt dịch vụ.

## Tiếp xúc sàn theo từng frame

Chạy trong build/studio sau khi tạo Stage.blend và Movement.blend. Để trống tên Grounded.blend. Lệnh thứ hai xuất bản sao đã chỉnh, hai lệnh kiểm tra không lưu thay đổi vào cảnh.

```sh
blender -b Stage.blend --disable-autoexec --python-exit-code 1 -P ../../studio/check_stage_contact.py
blender -b Movement.blend --disable-autoexec --python-exit-code 1 -P ../../studio/ground_showcase.py
blender -b Grounded.blend --disable-autoexec --python-exit-code 1 -P ../../studio/check_motion.py -P ../../studio/check_contact.py
```

- `states.pose` đặt độ cao ở tư thế chính. Khi các khớp xoay giữa hai mốc, điểm thấp nhất có thể đổi từ chân sang thân hoặc tóc. Nội suy vị trí gốc không tự bù được đổi điểm tựa này.
- `contact.measure(scene, tags, start, end)` lấy cặp (Z thấp nhất, Z gốc) theo nhân vật và frame, tính cả hai đầu. Dùng mesh sau modifier và tọa độ thế giới. Hộp bao chỉ dùng để bỏ qua các mesh chắc chắn ở cao hơn điểm thấp nhất.
- Gọi `contact.bake` sau khi hoàn tất chuyển động, trên bản sao. Truyền `floor_z` theo mặt phẳng thật và `airborne` là ánh xạ từng tên sang tập frame không cần chạm đất. Chỉ ghi khóa location Z của gốc. Trong lúc bay chỉ nâng nếu xuyên sàn. Dùng cả khoảng chuyển động vì thêm khóa có thể ảnh hưởng nội suy ngoài đoạn.
- Demo có mặt sàn ở −0,004 m và đoạn bay 349–360. Hai giá trị này chỉ áp dụng cho Movement. Sàn gỗ Stage ở −0,001 m. Khi tích hợp EP01 phải xác định đoạn bay hoặc điểm tựa khác từ diễn xuất thật. Kiểm tra lại tay, mắt và bố cục sau khi nâng hạ nhân vật.
- Giới hạn hiện tại gồm gốc không có parent hay constraint, mesh cứng hiện khi render, sàn phẳng, kiểm tra frame nguyên. Chưa giải quyết trượt ngang, khóa từng bàn chân, đường cong, ghế, va chạm với bàn hay khác biệt modifier giữa viewport và render.

Bài thử Stage kiểm tra hai rig tĩnh ở 740 frame. Demo kiểm tra từng nhân vật trên 475 frame tiếp đất với ngưỡng 0,1 mm và 12 frame nhảy. Sau khi mở lại file, check_contact.py duyệt toàn bộ đỉnh mesh tại 18 mốc mỗi nhân vật, kiểm tra cả chuỗi Hip → Knee → Ankle và chân đỡ tại các mốc đứng, chạy, lấy đà, tiếp đất.

## Khóa chân ngang và kiểm tra tầm với

Tạo lại Stage.blend bằng stage.py của cùng phiên bản để tờ giấy trắng có tên WhitePaper dưới Desk. Tờ xanh giữ tên NightPaper. Không dựa vào số thứ tự Block của bản cũ. Từ thư mục build/studio, chạy các kiểm thử sau trong tiến trình Blender riêng.

```sh
blender -b Stage.blend --disable-autoexec --python-exit-code 1 -P ../../studio/check_stage_support.py
blender -b Movement.blend --disable-autoexec --python-exit-code 1 -P ../../studio/check_foot_lock.py -- --save
blender -b Planted.blend --disable-autoexec --python-exit-code 1 -P ../../studio/check_foot_lock.py
```

Bỏ `-- --save` nếu chỉ cần kiểm thử. Bản sao Planted.blend tạo từ Movement.blend trong ví dụ này chỉ kiểm tra XY. Phép chỉnh Z là bước riêng. Không dùng mốc demo cho EP01.

### Khóa vị trí đế giày

Dùng trên bản sao sau khi xác định chân trụ và frame tiếp xúc. Ví dụ trong Blender khi đã thêm studio vào sys.path, với scene là cảnh demo đang mở

```python
from foot_lock import Hold, plan, bake_xy
holds = [Hold(340, 348, 340), Hold(361, 370, 370)]
positions = plan(scene, "Mia", 340, 370, holds)
bake_xy(scene, "Mia", 340, 370, holds)
```

- Hold nhận frame đầu, cuối, frame neo và tùy chọn một bên như `("L",)`. Mặc định khóa hai chân. Chỉ dùng khi giày không xoay hoặc đổi tỷ lệ. Nếu hai chân cần độ dịch khác nhau vượt dung sai, công cụ báo lỗi trước khi ghi. Với động tác lăn gót hoặc xoay bàn chân cần giải pháp khác.
- plan lấy mẫu trước khi chỉnh. bake_xy ghi riêng X/Y của gốc, pha dần phần bù giữa các đoạn, giữ vị trí tại hai đầu cửa sổ. Chừa khoảng pha nếu đầu hoặc cuối cần dịch. Cần duyệt lại tiếp xúc tay, camera, nội suy và đoạn nhảy vì toàn thân dịch ngang. Công cụ không tự tìm chân trụ, không xử lý IK hay mô phỏng chuyển động trên không.
- Kiểm thử theo dõi cùng một đỉnh đế giày mỗi đoạn, kiểm tra độ cao, hướng gốc, góc khớp chân và vị trí ngoài cửa sổ trên 487 frame. Bốn đoạn demo là 50–62, 238–253, 340–348 và 361–370. Kiểm thử Stage mô phỏng riêng một chân trụ và hai neo xung đột trong bộ nhớ.

### Kiểm tra tầm với

Gọi `reach.measure(scene, "Leo", "R", "WhitePaper")` sau scene.frame_set ở mỗi mốc tiếp xúc. Kết quả tính theo mét trên mesh sau modifier.

- arm_limit bằng tổng độ dài vai–khuỷu, khuỷu–cổ tay và khoảng cách từ cổ tay tới đỉnh bàn tay xa nhất. shoulder_distance là khoảng cách ngắn nhất từ vai đến bề mặt vật. shortfall dương chứng minh không thể chạm khi giữ nguyên vai và không kéo giãn tay. Giá trị 0 chưa chứng minh chạm được.
- nearest_hand_vertex là khoảng cách nhỏ nhất từ các đỉnh bàn tay tới bề mặt vật, không phải khoảng cách chính xác giữa hai mesh. intersects kiểm tra giao mặt tam giác, không đo độ xuyên hay xác nhận cầm nắm tự nhiên. Cần xem hình và kiểm tra vật cản riêng.
- Trên Stage ban đầu, vai phải Leo cách tờ trắng 471,69 mm trong khi tay vươn tối đa 325,70 mm. Cần di chuyển vai hoặc giấy trước lúc chạm. Kiểm thử kiểm tra cả hai tay và hai tờ giấy, sau đó tạm đặt giấy đi qua cổ tay để kiểm tra phát hiện giao mặt.

## Hướng nhìn của Mia và Leo

Chạy bằng Blender 4.3.2 trong build/studio với Stage.blend gốc. Bài thử chỉ dùng tọa độ mẫu của Bút, chấm sáp và hai ngôi sao. Không tải module acting, camera hay đạo cụ. Đây là kiểm tra rig độc lập, không dùng lịch này làm diễn xuất cho EP01.

```sh
blender -b Stage.blend --disable-autoexec --python-exit-code 1 -P ../../studio/check_gaze.py -- --save
blender -b GazeFixture.blend --disable-autoexec -o '//gaze-####' -F PNG -f 246,254
```

Bỏ `-- --save` để chỉ kiểm thử trong bộ nhớ. Tên GazeFixture.blend phải còn trống khi lưu. Hai ảnh mẫu dùng camera mặc định của Stage. Frame 246 kiểm tra nhắm mắt, frame 254 kiểm tra mở mắt và hướng tới tọa độ chấm. Bản thử không vẽ chấm lên giấy.

Trong Blender, sau khi thêm studio vào sys.path và đặt tư thế đầu, đo ở frame hiện hành trước khi cân nhắc ghi khóa.

```python
import gaze
scene.frame_set(254)
dot = (.089, -.186, .5625)
print(gaze.measure(scene, "Mia", dot))
```

- `error_deg` đo góc giữa tia từ tâm Eye qua tâm Pupil và hướng tới điểm thế giới. Mắt nhắm trả về None. Đây là chỉ số hình học của rig. Vẫn cần duyệt khả năng nhìn thấy vật, mức che khuất và biểu cảm từ góc camera.
- `usage` đo vị trí đồng tử cần thiết trên mặt phẳng mắt, chuẩn hóa theo ellipse bán trục 18 và 16 mm. Ngưỡng 1 dựa trên kích thước lòng trắng và mống mắt Stage. Nếu vượt ngưỡng, ưu tiên quay đầu hoặc thân về phía mục tiêu. Không kéo mắt ra ngoài biên.
- Trên bản sao chưa có khóa đồng tử, có thể gọi `gaze.bake(scene, "Mia", targets)` với ánh xạ frame sang điểm thế giới của riêng công cụ. Cần truyền tất cả các khóa trong một lần cho mỗi nhân vật. Đặt cả mốc bắt đầu và kết thúc vì Blender nội suy giữa các khóa và có thể giữ giá trị bên ngoài. Kiểm tra lại các frame trung gian khi đầu hoặc vật di chuyển. Không yêu cầu thay đổi định dạng cues.
- Công cụ kiểm tra cả hai mắt trước khi ghi, từ chối vùng 361–500, điểm phía sau mắt, mục tiêu ngoài tầm và điều khiển đã có hoạt ảnh trên cụm đồng tử. Chỉ ghi X/Z cục bộ của đồng tử, mống mắt và hai chấm sáng. Không thay đổi góc đầu, tỷ lệ chớp mắt, mí mắt, camera hay thoại. Dùng rig Stage với scale Eye đồng đều và vật liệu gốc. Khi đã có diễn xuất riêng cho đồng tử, chỉ dùng measure.
