# EP01 · A Star of My Own

Bản thử cho trẻ 3–6 tuổi. Một chiếc bút sáp trắng muốn tự vẽ ngôi sao. Mục tiêu là nhìn thấy cùng một màu hiện khác nhau trên hai nền. Thoại nháp tiếng Anh, dùng giọng riêng cho từng vai.

| Giây dự kiến | Hình ảnh và âm thanh | Thoại |
|---|---|---|
| 0–4 | Cận cảnh ngòi trắng rê trên giấy trắng. Tiếng sáp sột soạt. Vệt chỉ lộ khi nghiêng sáng. | Bút, lí nhí “Where did my star go?” |
| 4–9 | Leo cúi xuống bàn. Nhìn dưới tờ giấy rồi nhìn về phía hộp bút. | Leo “Did it fall off?” |
| 9–14 | Mia nhìn thấy bột sáp ở đầu ngòi. Bút chạm nhẹ lên góc giấy xanh đêm, để lại một chấm trắng. | Mia “Wait. What's that little dot?” |
| 14–18 | Hai bạn lùi ra. Bút nhìn giấy trắng rồi giấy xanh. Để trẻ đoán trước khi Bút chọn. | Bút “Can I try the dark one?” |
| 18–25 | **Đoạn đã dựng thử**. Giấy xanh trượt vào. Bút lật người, nối năm nét thành sao, đáp xuống và nảy lên. | Tiếng giấy, chạm bàn, quệt sáp. Không thoại trong đoạn thử. |
| 25–32 | Leo nghiêng giấy trắng dưới đèn. Ngôi sao đầu hiện mờ. Cả hai ngôi sao cạnh nhau. | Leo “There you are!” Mia “Same crayon. Different paper!” |
| 32–37 | Bút quay sang tờ xanh có các đốm nhỏ rồi nhìn hai bạn. | Bút “Room for a moon?” |

## Chạy lại đoạn 18–25 giây

Đã thử với Blender 4.3.2 CPU, Python 3 và FFmpeg. Chạy trong thư mục đầu ra trống từ gốc repo. Script tạo scene độc lập và ghi EP01.blend, frames, foley.wav, EP01.mp4 trong thư mục hiện hành.

```sh
mkdir -p build/ep01
cd build/ep01
blender -b --factory-startup --python-exit-code 1 -P ../../episodes/EP01/crayon.py -a
python3 ../../episodes/EP01/foley.py
ffmpeg -framerate 20 -i frames/%04d.png -i foley.wav -vf 'hqdn3d=5:4:3:3,format=yuv420p' -c:v libx264 -crf 16 -c:a aac -movflags +faststart EP01.mp4
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration EP01.mp4
```

Kiểm tra 140 hình, 7 giây, đường vẽ đi theo đầu bút, sao hoàn tất trước khi bút đáp. Âm thanh ghép ở bước FFmpeg. File Blender chỉ chứa cảnh Bút Trắng. Chưa dựng hai bạn nhỏ, thu giọng, kiểm thử với khán giả hoặc xuất bản.

## Giữ đạo cụ nhất quán giữa hai cảnh

Dựng lại toàn bộ 140 hình nếu dùng bản cũ chưa có WaxDot. Chấm sáp nay đi theo tờ giấy xanh trong insert. Xem [cách kiểm tra đạo cụ trên Stage](integration/README.md#đạo-cụ-hai-bên-đoạn-bút-trắng) trước khi ghép. Giữ cảnh insert và cảnh phòng vẽ tách biệt.
