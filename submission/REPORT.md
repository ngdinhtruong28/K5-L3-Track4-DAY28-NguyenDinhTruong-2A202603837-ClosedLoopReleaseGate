# Báo cáo & Phiếu phát hành v2 — Lab Day 28

- **MSHV:** 2A202603837
- **Họ và tên:** Nguyễn Đình Trường
- **Lớp:** L3/L4, Track 4

## 1. Dự đoán

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Frame drop khi replay | Không bằng 0; khoảng 14% vì phải đếm từng frame vượt 33,3 ms. |
| 2 | EgoMLP open/closed loop | Đứng đầu open-loop nhưng cuối closed-loop vì không phản ứng với vật cản. |
| 3 | Replay follower | Tạo nhiều va chạm đuôi giả; reactive agent sẽ loại bỏ chúng. |
| 4 | 0/30 collision | Chưa đủ chứng minh dưới 1%; cận trên 3/N khoảng 9,5%. |
| 5 | PercMLP_plus | ADE sẽ tốt hơn PercMLP nhờ dữ liệu closed-loop/DAgger. |

## 2. Replay và slice audit

Manifest thiếu `calib_id`; nếu thiếu trường này không thể xác định đúng calibration của lần chạy. V2 có latency trung bình **27,111896 ms**, nhưng frame-drop rate **0,143333**. Slice suy giảm là **day_occluded**, delta **-0,066**; `night_rain` tăng **+0,506**. GPU replay nằm trong tolerance, còn message-order bug có max absolute diff **0,22**.

## 3. Open-loop vs closed-loop

Open-loop winner là **EgoMLP**, ADE **0,031650 m**. Closed-loop winner là **PercMLP_plus**, score **0,963667**. Tương quan goodness Spearman là **-0,666886**, và winner bị đảo ngược. Đây là shortcut/covariate shift: EgoMLP dự đoán đẹp từ lịch sử vận tốc nhưng không xử lý vật cản; PercMLP chịu lệch phân phối khi tự điều khiển, còn DAgger giúp PercMLP_plus học các trạng thái do chính policy tạo ra.

## 4. Scenarios và reactive agent

Replay có **60/60** rear collisions, trong khi reactive có **0/60**; do đó loại bỏ **60** va chạm đuôi giả. Log tự nhiên phủ **9/20 ô**, coverage ratio **0,45**, nên còn 11 ô cần bổ sung dữ liệu. Cut-in grid crash rate: **PercMLP 1,0**, **PercMLP_plus 0,0**.

## 5. Diagnosis và release gate

- Wilson 95%: v1 **[0,738852; 0,919027]**, v2 monolith **[0,017149; 0,137007]**, v2 staged patch **[0,911447; 0,997052]**.
- Scene-cluster bootstrap của v2 staged patch: **[0,95; 1,00]**; discordant pairs **10**.
- Rule of three cho 0/30: **0,095034**, không đủ kết luận dưới 1%.
- Oracle bottleneck #1 là **planner**, gain **+0,9**.
- Safety shield chọn `shield_ttc_s=1,1 s`, `shield_brake=1,6 m/s²`; held-out collision rate **0,0**, mean closed-loop score **0,988889**.

| Candidate | Decision | Failed rules |
|---|---|---|
| `v2_monolith` | ROLLBACK | R2, R3, R4, R5, R6 |
| `v2_dagger_only` | HOLD | R2, R3 |
| `v2_staged_patch` | PROMOTE | none |

Phương án chọn là **`v2_staged_patch` / PROMOTE**. Stress curve tại 0/100/200 ms lần lượt: v1 **[0,85; 0,85; 0,85]**, v2 unpatched **[0,95; 0,95; 0,95]**, v2 patched **[0,983333; 0,983333; 0,983333]**. Curve phẳng trên mô phỏng này; R6 đạt là tín hiệu tốt nhưng chưa đủ chứng minh chịu mọi độ trễ lớn hơn.

B1–B4 đã sửa tại `starter/replay.py`, `starter/open_vs_closed.py`, `starter/diagnosis.py`, và `starter/release_gate.py`.

## 6. Đối chiếu và kế hoạch

Các dự đoán 1–5 đều phù hợp với kết quả chính. Replay cứng dùng lại chuyển động của follower nên có thể gán nhầm va chạm cho planner an toàn; reactive follower cập nhật hành động theo quan sát nên loại bỏ artifact này. Coverage 45% cho thấy log lệch phân phối; 10 discordant pairs là các kịch bản cần phân tích riêng.

Trước release tiếp theo, thu thêm `day_occluded`, cut-in gap nhỏ, wet-road và các trạng thái có detector delay; chạy candidate mới ở shadow mode, ghi prediction/latency/collision theo cùng seed, rồi chỉ promote khi các gate giữ được trên held-out và phần cứng.
