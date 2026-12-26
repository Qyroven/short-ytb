# HANDOFF · EP01 Camera, Cinematography & Lighting (Issue #3)

## Bản bàn giao ngắn (mẫu `AGENTS.md`)

```text
2026-12-26 (giờ Việt Nam) | Antigravity | Issue #3 (EP01 Camera & Ánh sáng phòng vẽ) | Đã push, mở PR chờ duyệt & merge
Đã làm: tạo episodes/EP01/camera/shots.json, apply.py, validate.py và HANDOFF.md trên nhánh antigravity/ep01-camera (worktree riêng từ main 83b8a0c).
Đã kiểm tra: tái tạo Stage.blend bằng studio/stage.py trên Blender 5.3.0 (Apple M5 Pro), chạy validate.py (Python + Blender 3D projection: PASS 740 frame liên tục, giữ riêng 361–500 với 1 marker tại 361 và tiếp cảnh 501, không cắt tóc/mũ Mia & Leo, không khuất mắt, chuẩn trục bàn -Y), render xem trước thực tế 10/10 cảnh và benchmark Cycles CPU / Eevee. Còn thiếu: chưa ghép với diễn xuất thực tế của Claude (#2) do #2 chưa merge.
Quyết định / Đề xuất: giữ nguyên 12 camera tham chiếu của studio/stage.py, tạo 10 camera riêng EP01_Cam_* + 1 đèn raking EP01_Desk_Raking_Key; dùng Eevee 1080p (~2.57s/frame) cho animatic/duyệt nhanh và Cycles OIDN cho bản chốt.
Bước tiếp theo và vướng mắc: chờ chủ repo duyệt PR và Codex tổng hợp vào MEMORY.md; sau khi Claude (#2) hoàn thành acting sẽ chạy lại validate.py trên cảnh đã ghép để kiểm tra cử động cúi/nghiêng thực tế.
```

---

## 1. Phạm vi tệp đã tạo (chỉ trong `episodes/EP01/camera/`)

| Tệp | Chức năng |
| :--- | :--- |
| `shots.json` | Kịch bản góc máy & ánh sáng cho toàn bộ `1–740` frame (`20 fps`), bảo toàn đoạn `361–500` cho insert Bút Trắng. |
| `apply.py` | Module an toàn khi import (không sửa scene lúc import), cung cấp `apply(scene)` tạo camera `EP01_Cam_*`, gắn timeline markers, cài DoF, easing mượt (an toàn cho trẻ 3–6 tuổi) và keyframe ánh sáng phòng vẽ. |
| `validate.py` | Kiểm thử tự động 2 tầng (thuần Python + trong Blender 3D): kiểm tra liên tục `1–740`, khóa `361–500`, va chạm tường/bàn, cắt tóc/chóp mũ, khuất mắt, trục bàn 180 độ, kèm tùy chọn render preview & benchmark. |
| `HANDOFF.md` | Nhật ký bàn giao để Codex tổng hợp vào `MEMORY.md`. |

---

## 2. Danh sách góc máy & ánh sáng EP01 (`1–740` @ `20 fps`)

Toàn bộ camera giữ trục khán giả ở phía **`-Y` (`y < -0.50`)** hướng về bàn để giữ nhất quán hướng màn hình: **Mia luôn bên trái**, **Leo luôn bên phải**, **Bút Trắng ở trung tâm tiền cảnh**.

| Shot / Marker | Frame | Giây | Góc máy & Mục tiêu | Ánh sáng (`lighting_mood`) |
| :--- | :---: | :---: | :--- | :--- |
| `S01_Crayon_Macro` | `1–80` | 0–4s | Macro cận Bút Trắng trên giấy trắng, đẩy máy nhẹ, DoF `f/4.5` | `raking_white_paper` (tăng đèn bàn xiên để lộ nét sáp) |
| `S02_Leo_Peek` | `81–140` | 4–7s | Trung cận Leo bên phải, thấy mép bàn & ống bút | `bright_playful_room` |
| `S03_TwoShot_Search` | `141–180` | 7–9s | Hai bạn trung cảnh đối xứng, đủ khoảng trống đỉnh đầu | `bright_playful_room` |
| `S04_Mia_Notice` | `181–230` | 9–11.5s | Trung cận Mia bên trái, giữ trọn 2 búi tóc xoăn lệch (`z=1.318`) | `bright_playful_room` |
| `S05_Dot_Reveal` | `231–280` | 11.5–14s | Macro góc cao xuống giấy xanh đêm `NightPaper` & Bút Trắng | `dot_discovery_focus` |
| `S06_StepBack_Choice` | `281–325` | 14–16.25s | Toàn/trung rộng lùi nhẹ tạo không gian cho Bút Trắng chọn | `dot_discovery_focus` |
| `S07_Crayon_Decide` | `326–360` | 16.25–18s | Cận mặt bàn cân đối giữa giấy trắng và giấy xanh để trẻ đoán | `dot_discovery_focus` |
| **`INSERT_361_500`** | **`361–500`** | **18–25s** | **1 marker duy nhất tại 361** giữ chỗ cho 140 frame `crayon.py`, không cắt cảnh chen giữa | `insert_hold` |
| `S08_Tilt_Light_Reveal` | `501–575` | 25–28.75s | Tiếp cảnh tại 501: Leo nghiêng giấy dưới đèn bàn ấm | `lamp_tilt_reveal` (đẩy ấm đèn xiên bàn lên `42W`) |
| `S09_TwoStars_Compare` | `576–640` | 28.75–32s | Góc 3/4 trên cao thấy rõ cả 2 tờ giấy, Bút Trắng và 2 bạn | `lamp_tilt_reveal` |
| `S10_Moon_Ending` | `641–740` | 32–37s | Cảnh kết lùi chậm ấm áp, Bút Trắng nhìn hai bạn | `warm_ending_glow` |

---

## 3. Kết quả kiểm thử thực tế (Blender 5.3.0 · Apple M5 Pro)

### 3.1. Kiểm tra tự động (`validate.py`)
```sh
python3 episodes/EP01/camera/validate.py
blender -b Stage.blend --python-exit-code 1 -P episodes/EP01/camera/validate.py
```
- **Python spec check:** `PASS` — đủ `1..740`, không hở/chồng frame, `361..500` độc lập, toàn bộ đường đi camera nằm trong phòng và ngoài khối bàn, tuân thủ trục `-Y`.
- **Blender 3D projection check:** `PASS` — kiểm tra tại khung đầu/giữa/cuối của mọi shot:
  - Không cắt búi tóc cao nhất của Mia (`z=1.318m`) và 2 chóp mũ của Leo (`z=1.235m`).
  - Mắt `Mia.L/R.Eye` và `Leo.L/R.Eye` nằm gọn trong vùng an toàn khung hình.
  - Hướng màn hình nhất quán (`Mia NDC_x < Leo NDC_x` ở mọi cảnh hai bạn).
  - Không thay đổi 12 camera tham chiếu của `studio/stage.py`, không sửa diễn xuất/transform của `Mia`, `Leo`, `Crayon`.
- **Kiểm tra thị giác thực tế:** Đã render 10 ảnh preview `960x540` (Cycles 16s + OIDN) và 2 ảnh `1920x1080` trong thư mục tạm ngoài repo; kiểm tra trực tiếp từng khung hình xác nhận bố cục cân đối, bokeh DoF sạch, ánh sáng ấm tự nhiên. *(Không commit ảnh hay `.blend` lên Git.)*

### 3.2. Benchmark Render thực tế (Cảnh `S03_TwoShot_Search`, frame `160`)

| Cấu hình (`Blender 5.3.0`, Apple M5 Pro 16-core) | Thời gian / frame | Peak RSS | Ước tính 600 frame chính | Ước tính 740 frame | Nhận xét chất lượng |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Cycles CPU** (`960x540`, 16 samples, OIDN) | **3.26 s** | 1.31 GB | ~32.6 phút | ~40.2 phút | Mịn, đủ rõ để duyệt bố cục & ánh sáng |
| **Cycles CPU** (`1920x1080`, 32 samples, OIDN) | **25.96 s** | 3.56 GB | ~259.6 phút (~4.3 giờ) | ~320.2 phút | Ánh sáng phản xạ & bóng tiếp xúc rất mịn (chuẩn phát hành) |
| **Eevee** (`1920x1080`, 32 samples) | **2.57 s** | 3.60 GB | **~25.7 phút** | **~31.7 phút** | Nhanh gấp 10x, sắc nét, lý tưởng cho animatic & kiểm tra chuyển động |
| **Cycles Metal GPU (headless `-b`)** | *Treo > 120s* | — | — | — | Bị đứng ở bước khởi tạo kernel Metal/OIDN trong chế độ headless CLI; cần kiểm tra thêm ở chế độ GUI/trình biên dịch shader hoặc dùng CPU/Eevee cho batch CLI. |
| **Colab Pro Tesla T4** (`OPTIX`, Blender 4.3.2, `960x540`, 16s, OIDN) | **13.72 s** | — | ~137.2 phút | ~169.2 phút | Đã đo thực tế trên Colab Pro (`Untitled15.ipynb`), tự tạo và lưu ảnh vào `/MyDrive/short-ytb-renders/`. |
| **Colab Pro Tesla T4** (`OPTIX`, Blender 4.3.2, `1920x1080`, 32s, OIDN) | **42.97 s** | — | ~429.7 phút | ~530.0 phút | Chậm do OIDN mặc định chạy trên 2 vCPU của máy chủ T4 (tăng lên 64s chỉ mất `48.73s`). Khuyến nghị bật `scene.cycles.denoiser = 'OPTIX'` (GPU denoiser) hoặc chọn L4 GPU khi render hàng loạt trên Colab. |

---

## 4. Ghi chú tích hợp cho Codex & Claude

- **Cách tích hợp từ `studio`:** Gọi `from episodes.EP01.camera.apply import apply` rồi chạy `apply(bpy.context.scene)` **sau** khi dựng `Stage.blend` và **độc lập** với module diễn xuất `episodes/EP01/acting/apply.py` của Claude (#2).
- **Khuyến nghị sau khi ghép #2 + #3:** Chạy lại `validate.py` trên cảnh đã có diễn xuất của Mia & Leo để kiểm tra lại khoảng trống đỉnh đầu khi Leo cúi xuống bàn (`81–140`) và khi hai bạn lùi bước (`281–325`).
- **Không tự sửa `MEMORY.md` trong PR này** theo đúng quy định của Issue #3 và `ops/antigravity.md` để Codex tổng hợp tập trung vào `MEMORY.md`.
