# Phản tư và khai báo sử dụng AI — Lab Day 28

## 1. Khai báo

Tôi đã dùng ChatGPT/Codex để đọc contract, gợi ý cách triển khai các hàm thống kê và kiểm tra các ca biên. Tôi tự xem xét mã nguồn mô phỏng, áp dụng thay đổi vào năm file trong `starter/`, chạy test và đối chiếu kết quả JSON trước khi hoàn thiện báo cáo.

## 2. Kiểm chứng độc lập

Tôi chạy toàn bộ test CP1–CP5: **20 passed**. Ngoài ra `python run.py all` đạt **CP1, CP2, CP3, CP4, CP5**, sinh đủ JSON/PNG evidence. Các kiểm tra độc lập gồm: `realtime_drop_rate([20,22,24,42]) = 0,25`, `rule_of_three_upper_bound(30)=0,095034`, collision closed-loop score bằng 0, và release plan chọn `v2_staged_patch` với `PROMOTE`. Test môi trường tổng thể còn thiếu matplotlib trong Python hệ thống, nên pipeline được chạy bằng môi trường `P-133-p1-env` có đủ dependency.
