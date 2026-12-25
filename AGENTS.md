# Quy tắc chung cho mọi agent

Áp dụng cho ChatGPT/Codex, Claude và Antigravity. Dùng tiếng Việt khi bàn giao. Nguồn chung là https://github.com/Qyroven/short-ytb trên nhánh `main`. Không giả định đã đọc được chat của công cụ khác.

## Khi bắt đầu hoặc tiếp tục

1. Đọc README.md, AGENTS.md, MEMORY.md bản mới nhất và Issue liên quan, gồm bình luận mới, PR và nhánh đang làm. Nếu không có số Issue, xem yêu cầu đang mở của chủ dự án. Phân biệt yêu cầu của chủ dự án với đề xuất của AI hoặc người ngoài. Không tự chọn giữa các yêu cầu mâu thuẫn.
2. Kiểm tra quyền đọc, ghi và phiên bản đang dùng. Nếu chỉ có bản cũ, nêu rõ. Xem có ai đang làm cùng việc không. Khi có quyền, ghi nhận việc đang làm và tên agent trong Issue để tránh trùng.
3. Codex và Antigravity có thể dùng chung thư mục trên máy. Kiểm tra `git status -sb`, nhánh và thay đổi chưa commit trước khi sửa. Fetch trước khi đồng bộ. Chỉ fast-forward khi an toàn. **Một thư mục chỉ có một agent ghi tại một thời điểm.** Khi song song dùng worktree và nhánh riêng. Không đổi nhánh dưới tay nhau, không stash, reset, ghi đè hay commit thay đổi của bên khác.
4. Claude Web hoặc ChatGPT trên web đọc từ GitHub. File chưa push và tệp chỉ có trên máy không hiện trên web. Không suy đoán nội dung file thiếu.

## Khi có tiến độ và trước khi kết thúc

- **Bắt buộc cập nhật MEMORY.md sau mỗi mốc có thay đổi** kể cả khi bị chặn hoặc đổi quyết định. Ghi trạng thái hiện tại, kết quả kiểm tra, việc tiếp theo và thêm một dòng nhật ký. Tách đề xuất khỏi quyết định của chủ dự án. Giữ lịch sử có ích, đưa chi tiết dài vào Issue hoặc PR. Phiên chỉ đọc và không có thông tin mới thì không tạo commit rỗng.
- Đọc lại bản mới nhất trước khi ghi. Hợp nhất phần bổ sung của agent khác, không thay cả file bằng bản cũ. Chỉ đưa các file thuộc nhiệm vụ vào commit. Khi được phép, đẩy thay đổi cùng bộ nhớ lên branch và liên kết PR với Issue. Phân biệt rõ local, đã push, chờ merge và đã vào main. Không force-push.
- Nếu chỉ bình luận được, để bản bàn giao trong Issue và ghi “chờ đồng bộ MEMORY.md”. Nếu không ghi được GitHub, trả cùng bản bàn giao trong chat. Agent có quyền ghi tiếp theo kiểm tra và đồng bộ phần còn thiếu. Không báo đã lưu khi chưa xác minh.
- Mẫu bàn giao ngắn dùng cho cả ba công cụ

```text
Ngày (giờ Việt Nam) | Agent | Issue hoặc nhiệm vụ | Trạng thái
Đã làm và nơi tìm kết quả (file, branch, PR)
Đã kiểm tra gì, còn thiếu gì
Quyết định đã chốt hoặc đề xuất đang chờ
Bước tiếp theo và vướng mắc
```

## Giới hạn

Repo công khai. Không ghi khóa, tài khoản, dữ liệu riêng, chat thô hay tài sản chưa được phép công bố. Không đưa kho render lớn vào Git. Không phát sinh phí API, thay đổi quyền, tự đăng video hoặc công bố tài sản khi chưa được chủ dự án cho phép. Kiểm tra nguồn và quyền sử dụng hình, giọng, âm nhạc cùng độ phù hợp lứa tuổi trước khi phát hành.
