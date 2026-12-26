# EP01 · Bản hướng dẫn diễn xuất cho Claude

Dùng cùng [Issue #2](https://github.com/Qyroven/short-ytb/issues/2) và [kịch bản](../README.md). Đây là đề xuất dàn cảnh của Codex. Chủ dự án chưa duyệt các mốc chi tiết. Đọc main và bình luận mới trước khi làm. Giữ công việc trong episodes/EP01/acting/ trên claude/ep01-acting. Nếu đã có bản nháp, so sánh và sửa trên bản đó. Không cần làm lại từ đầu.

## Trẻ cần thấy gì khi tắt tiếng?

Bút muốn vẽ được ngôi sao của riêng mình. Khán giả cần thấy Bút đã cố vẽ, thấy chấm trắng trên giấy xanh trước khi nghe giải thích, rồi tự nhận ra ngôi sao đầu vẫn còn. Thử xem ở kích thước nhỏ, tắt phụ đề. Nếu không biết nhân vật đang nhìn vật nào, chỉnh hướng đầu, mắt và khoảng dừng trước khi thêm thoại.

Mia tóc hai búi, yếm vàng, bên trái màn hình ở góc chính. Bé quan sát kỹ, thường dừng tay trước khi phát hiện điều mới. Leo mặc hoodie đỏ, bên phải, phản ứng nhanh và hay thử một giả thuyết bằng hành động. Bút nhỏ, hơi nhút nhát, tự chọn nền và tự vẽ. Cho Bút biểu đạt qua trục thân, độ nghiêng và thời gian giữ tư thế. Mỗi nhịp chỉ một vai dẫn sự chú ý. Tránh cả ba nhún, chớp hoặc há miệng cùng lúc.

## Gợi ý theo khung hình

Các khoảng theo bảng shot đang đề xuất ở [PR #5](https://github.com/Qyroven/short-ytb/pull/5). Dùng như tham khảo, không import mã PR. Một frame dài 50 ms. Thời điểm thoại là nháp cho đến khi có giọng thật.

| Frame | Hành động và điểm dừng | Thoại tiếng Anh |
|---|---|---|
| 1–80 | Bút đi hết nét, ngẩng lên chờ, cúi sát nhìn lại rồi hơi rụt xuống. Cho khán giả nhìn khoảng trắng. Nếu nét chưa bám ngòi, bàn giao đường ngòi cho Codex. | Bút nhỏ giọng “Where did my star go?” |
| 81–140 | Leo nhìn mép giấy trước, nghiêng vai rồi cúi đầu tìm dưới mép. Giữ một tay gần bàn, tay kia mở nhẹ. Miệng nhỏ tròn ở “off”, sau đó khép. Không dang ngang hai tay. | Leo hỏi thật lòng “Did it fall off?” |
| 141–180 | Leo liếc sang cốc bút rồi đầu mới quay theo. Bút có thể khựng và kiểm tra ngòi của mình như vừa hiểu nhầm câu hỏi. Chỉ giữ trò đùa nếu đọc được trong góc rộng. Mia vẫn nhìn đầu sáp. | Im, để câu hỏi có thời gian gây cười. |
| 181–230 | Mia ngừng cử động, hơi nâng một chân mày và ghé nhìn ngòi. Leo dừng tìm sau Mia một nhịp. | Mia “Wait.” |
| 231–280 | Bút chạm giấy xanh khoảng 254, nhấc ngòi và rời sang bên. Hai mắt Mia cùng hội tụ ở chấm. Dành khoảng trống để thấy chấm. | Mia “What's that little dot?” khi chấm đã lộ. Nếu thiếu thời gian, kéo câu sang đầu cảnh sau. |
| 281–325 | Mia và Leo nhường chỗ lệch nhịp. Bút nhìn tờ trắng, dừng, rồi hướng về nền xanh. Giữ yên vài frame để trẻ chọn. | Kết thúc câu của Mia nếu cần. |
| 326–360 | Bút vươn thẳng, hơi nghiêng về phía hai bạn khi xin thử rồi quay lại giấy xanh. Để đủ thời gian nói tự nhiên, có thể bắt đầu câu trước 326. Kết thúc cả âm cuối trước 361. | Bút “Can I try the dark one?” |
| 361–500 | Chỉ insert 140 hình của Codex. Không thêm key diễn xuất, thoại hay phụ đề thoại. Kiểm tra cả đuôi âm và nội suy qua biên. | Chỉ hiệu ứng có sẵn. |
| 501–575 | Trở lại sau khi Bút đáp. Leo chú ý tờ trắng, đưa tay đến mép trước 565, theo điểm nắm khi giấy nâng. Mắt đi theo nét sáp đang sáng dần. | Leo nhận ra “There you are!” |
| 576–640 | Giữ tay theo giấy tới 594, hạ về bàn tại 612. Mia nhìn sao trên hai nền lần lượt. Tránh đưa tay che sao. | Mia “Same crayon. Different paper!” |
| 641–740 | Bút nhìn phần trống cạnh sao, quay lại hỏi. Hai bạn trao nhau ánh mắt rồi mỉm cười, giữ hình cuối. Đừng vẽ sẵn mặt trăng. | Bút tinh nghịch “Room for a moon?” |

## Tiêu chí bàn giao

- Giữ apply(scene) không có tác dụng phụ khi import. Không thay camera, ánh sáng, vật liệu nền, giấy hoặc thời lượng. Không import PR khác. Ghi rõ trong HANDOFF cách chạy trên Stage gốc, đường dẫn cues.json, các khớp đã khóa và các mốc cần Codex ghép.
- Rà ở 20 fps và dừng tại 80/81, 140/141, 230/231, 253/254/255, 360/501, 565/575/594/612, 740. Kiểm tra lông mày không xuyên tóc, miệng còn đọc được, đồng tử cùng mống mắt và hai đốm sáng di chuyển thành cụm. Khi mắt cần đi quá xa, xoay đầu và thân trước. Giữ vai thư giãn và kiểm tra cổ tay với mặt bàn.
- Mỗi câu có mốc bắt đầu và kết thúc, người nói, nội dung. Chỉ người đang nói chuyển khẩu hình theo âm tiết. Đưa về khép môi giữa cụm từ. Không co giãn cả đầu để giả lập nói. Chưa có giọng thật thì ghi rõ đây là nhịp thử. Không cần TTS hoặc dịch vụ ngoài.
- Nếu đã có hệ miệng, giữ nó và mô tả đối tượng điều khiển, cách ẩn Smile cũ và lúc trả về nghỉ. Nếu chưa có, có thể ghi các mốc Rest, Worry, Oh, Talk, Smile, Joy trong bàn giao để Codex chuyển sau. Chỉ là gợi ý, không đổi schema bắt buộc. Không chạy hai hệ miệng đồng thời.
- Khi đã có quyền ghi, xác nhận ở #2, mở hoặc cập nhật một PR. Nếu không ghi được, xuất patch văn bản chỉ chứa acting/ kèm kết quả kiểm thử và phần còn thiếu. Không đưa video hoặc tài sản riêng lên repo.
