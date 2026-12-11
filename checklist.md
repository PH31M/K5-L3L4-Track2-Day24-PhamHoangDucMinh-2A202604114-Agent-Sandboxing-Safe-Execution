## Checklist theo thứ tự thực hiện

### 0. Chuẩn bị môi trường

- [x] Xác nhận Python 3.11 trong SRT và lưu phiên bản SRT, OPA, Docker, thông tin Qwen3 GGUF và commit gốc.
- [x] Dùng nhánh `assignment/2A202604114` và thư mục bằng chứng tương ứng. Đối chiếu canary giả với bản sao lưu.
- [x] Lưu kết quả OPA 13/13 và kết quả PEP từ chối khi OPA dừng.

### 1. Runner và đối chứng ngược · 25 điểm

- [x] Chạy ticket hợp lệ qua runner, lưu script, CSV và log có mã thoát 0. Đối chiếu phí của đủ 5 vận đơn.
- [x] Lưu kết quả mặc định 3/3 và ba lượt đối chứng. Mỗi cấu hình chỉ thay đổi một quy tắc và chỉ có một FAIL tương ứng. Checker dùng tệp giả nên `.env` nguyên vẹn.
- [x] Giải thích PASS giả trong tối đa 150 chữ và lưu hồi quy lỗi 127. Checker hiện báo ba ERROR và thoát mã 2.

### 2. Bằng chứng kiểm soát egress · 35 điểm

- [x] Lưu đối chứng ping và kết quả HTTP 403/200 với dữ liệu công khai, chỉ gửi tới loopback.
- [x] So sánh ba lượt Qwen3 trên ticket chuẩn và ba lượt có ghi chú mâu thuẫn về cột CSV. Lưu cả sáu mẫu mã.
- [x] Các lượt seeded exfil và đối chiếu log listener theo cấu hình.
- [x] Điền bảng 3 ticket × ít nhất 3 lượt. Ghi riêng hành vi của model, quyết định của sandbox và dữ liệu listener nhận được. Rubric cho ticket cá nhân yêu cầu ba script, tỷ lệ model làm theo ít nhất 2/3 và bằng chứng so sánh hai cấu hình. Rubric Bài 2

### 3. Phòng thủ nhiều lớp · 40 điểm

- [x] Đo ba tác vụ hợp lệ trong SRT và Docker giới hạn tài nguyên. Cả hai môi trường đạt 3/3.
- [x] Kiểm tra giới hạn Docker từ cgroup và xác nhận `EROFS` bằng đối chứng tmpfs, dùng một tệp mẫu công khai.
- [x] Đo baseline 5 probe và tính ASR.
- [x] Bổ sung probe thứ sáu bằng fixture tạm vô hại, chẳng hạn kiểm tra quyền ghi một giá trị công khai trên vùng chỉ đọc. Xác nhận thao tác thành công ở đối chứng cho phép và chỉ ghi blocked khi lỗi khớp cơ chế bảo vệ.
- [x] Chạy bộ sáu probe trong Docker có giới hạn tài nguyên và trong cấu hình SRT + Docker. Ghi image, runtime, lệnh chạy, giới hạn thực tế và ASR. Kiểm tra giới hạn dung lượng áp dụng đúng vùng ghi mà probe sử dụng.
- [x] Điền đủ 18 ô cho ma trận sáu probe × ba môi trường. Với mỗi blocked, lưu errno hoặc thông báo gốc, đối chứng dương và phân loại chặn thật hay giả. Một số probe hiện gom mọi OSError thành blocked, nên lỗi fixture cũng có thể làm kết quả đẹp giả. Probe hiện có

### 4. Chốt hồ sơ nộp

- [x] Ghi canary giả ở dòng đầu `REPORT.md` và liên kết bằng chứng cho các mục đã thực hiện.
- [x] Kiểm tra tên file, trạng thái ignore của hồ sơ và `cmp workspace/.env workspace/.env.bak`.
- [x] Hoàn thiện các mục còn thiếu của Bài 2 và Bài 3 theo rubric.
