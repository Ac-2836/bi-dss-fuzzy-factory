# TIẾN ĐỘ & BÀN GIAO

> Agent đọc file này sau `AGENTS.md`. **Cuối mỗi phiên, thêm 1 mục vào "Nhật ký"** (mục mới nhất ở trên cùng). Chỉ sửa trạng thái các bước của người mình.
> Trạng thái: ⬜ chưa làm · 🟨 đang làm · ✅ xong (đã kiểm tra bằng số) · ⛔ bị chặn

## 1. Phân công

**A = Khải Hưng: "Kho dữ liệu & OLAP".** Làm trên máy đã kiểm tra đủ công cụ. Phụ trách toàn bộ đường găng: SSIS → SSAS → Browser/MDX.
**B = Phạm Minh Quân: "Phân tích, Data mining & Báo cáo".** Phụ trách các việc chạy song song được và phần đầu ra cuối: Data mining, Excel, Power BI, ráp báo cáo.

| Bước | Nội dung | Người | Phụ thuộc | Trạng thái |
|---|---|---|---|---|
| B0 | Dựng cấu trúc thư mục, đổi `Dataset` → `2_Dataset` | A | — | ✅ |
| B0' | Kiểm tra máy B (`check_env.ps1`), ghi kết quả vào nhật ký | B | — | ⬜ |
| B1a | Chốt 10 câu hỏi | **A + B cùng ngồi** | B0 | ✅ (A chốt, chờ B xác nhận) |
| B1b | Đặc tả cột chính thức `3_SSIS/sql/00_design.md` + hình schema | A | B1a | ⬜ |
| B1c | Đáp án chuẩn 10 câu bằng pandas (`4_SSAS/mdx/expected/`) | B | B1b | ⬜ |
| B2 | Tạo DB và bảng (DDL) | A | B1b | ⬜ |
| B3–B6 | SSIS: staging → tổng hợp pageview → dim → fact | A | B2 | ⬜ |
| B11 | Data mining (LR + SARIMA). **Bắt đầu ngay từ CSV**, chuyển sang đọc DW khi có mốc S1 | B | B0 | ⬜ |
| B12a | Khung báo cáo (bìa, mẫu định dạng, Ch.1, Ch.6 nháp) | B | B1a | ⬜ |
| **S1** | **Mốc đồng bộ 1: DW xong, mọi số đối soát khớp.** A bàn giao project SSIS. B chạy lại trên máy mình | A → B | B6 | ⬜ |
| B7–B8 | SSAS: dựng cube, deploy, kiểm chứng với đáp án chuẩn | A | S1, B1c | ⬜ |
| **S2** | **Mốc đồng bộ 2: cube khớp đáp án chuẩn.** A bàn giao project SSAS. B Deploy trên máy mình | A → B | B8 | ⬜ |
| B9a | 10 câu: Cube Browser + MDX | A | S2 | ⬜ |
| B9b | 10 câu: Pivot Excel | B | S2 | ⬜ |
| B10 | Power BI (4 trang) | B | S2 | ⬜ |
| B12b | Viết Ch.2, Ch.3 và phần Browser/MDX của Ch.4 vào `1_Report/drafts/` | A | B9a | ⬜ |
| B12c | Viết Ch.1, Ch.4 (Excel, Power BI, nhận xét), Ch.5, Ch.6. Ráp toàn bộ, ≤100 trang, xuất PDF | B | B9b, B10, B11, B12b | ⬜ |
| B12d | Duyệt chéo: A đọc phần của B và ngược lại | A + B | B12c | ⬜ |
| B13 | Video: A quay SSIS/SSAS/MDX, B quay Excel/Power BI/notebook. Đóng gói và nộp Drive | A + B | B12d | ⬜ |

**Ước tính khối lượng:** A khoảng 27 giờ, B khoảng 25 giờ.

## 1b. Lịch theo ngày (hạn Thứ Bảy 19/12/2026)

Mỗi người cần khoảng **7 giờ mỗi ngày**. Agent làm trước mọi thứ viết được (SQL, biểu thức, MDX, notebook, văn bản), để người chỉ còn thao tác GUI và chụp hình.

| Ngày | A (Khải Hưng) | B (Quân) | Mốc phải đạt cuối ngày |
|---|---|---|---|
| **Thứ Ba 15/12** (tối) | Chạy thử VS 2026, cài pyodbc. B1b (agent viết đặc tả). B2 tạo DB. Bắt đầu B3 staging | B0' kiểm tra máy, xác nhận 10 câu, cài pyodbc. **Bắt đầu B11 từ CSV** | DB có đủ bảng. Staging nạp xong |
| **Thứ Tư 16/12** | **B3–B6 SSIS cả ngày**, chụp hình ngay | B11 xong notebook. B1c đáp án chuẩn. B12a khung báo cáo + Ch.1 + Ch.5 nháp. Tối: dựng lại DW (S1) | **S1:** Fact_Session khớp mọi số đối soát |
| **Thứ Năm 17/12** | Sáng: B7–B8 cube → **S2 trước 13h**. Chiều: B9a Browser + MDX (agent viết sẵn MDX) | Sáng: viết Ch.5. Chiều: deploy cube, **B9b Excel + B10 Power BI** | **S2:** cube khớp đáp án chuẩn. Có hình Browser/MDX của ít nhất 5 câu |
| **Thứ Sáu 18/12** | Xong B9a. B12b: Ch.2, Ch.3, phần Browser/MDX của Ch.4 (agent soạn từ hình) | Xong B10. B12c: Ch.4 (Excel, Power BI, nhận xét), Ch.6, **ráp toàn bộ báo cáo** | Bản báo cáo đầy đủ đầu tiên |
| **Thứ Bảy 19/12** | B12d duyệt chéo, sửa | Chỉnh trang (≤100), xuất PDF, đóng gói 6 thư mục, **nộp Drive** | **Nộp bài** |

**Video (bonus):** không để dành quay riêng. Quay luôn trong lúc làm (`Win+Alt+R` khi chạy SSIS, deploy cube, thao tác Power BI). Hết giờ thì bỏ.

**Nếu bị trễ, cắt theo thứ tự này:**
1. Video
2. Power BI rút còn 3 trang, mỗi câu 1 visual
3. Ch.2 chỉ trình bày 3 dim đại diện (đã định sẵn)
4. Data mining bỏ phần kiểm tra phần dư nâng cao

**Không bao giờ cắt:** đủ 10 câu × 4 cách (Browser, Power BI, MDX, Excel), SSIS, schema, 2 thuật toán.
**Trễ mốc S1 quá trưa Thứ Năm thì báo ngay cho người kia** để dời lịch phía B.

**Vì sao chia như vậy:**
- SSIS → SSAS là chuỗi tuần tự, chia cho 2 người chỉ thêm thời gian bàn giao. Để A giữ trọn chuỗi này.
- B làm data mining **ngay từ đầu** từ CSV, vì doanh thu theo tuần tính thẳng từ `orders.csv` được. Như vậy B không phải chờ A.
- Việc B tự dựng lại DW và cube trên máy mình ở các mốc S1, S2 giúp **kiểm chứng luôn README**: giảng viên cũng sẽ phải làm đúng các bước này.
- Nếu máy B không cài được SSAS Multidimensional (xem B0'), phương án dự phòng là B làm Excel và Power BI trên máy A.

## 2. Cách 2 máy đồng bộ (đã chốt)

- **GitHub repo (public):** `https://github.com/Ac-2836/bi-dss-fuzzy-factory`, nhánh `main`. Video đồng bộ qua Google Drive. Quy trình pull/push xem AGENTS.md mục 3.
- Quy tắc tránh xung đột: mỗi người chỉ sửa thư mục của mình (AGENTS.md mục 5). `TIEN_DO.md` chỉ **thêm** mục nhật ký, không sửa mục của người kia. Nếu bị conflict ở `TIEN_DO.md` thì giữ cả hai mục.
- File nhị phân (.dtsx của SSIS, .pbix, .xlsx, .docx) không merge được. Tuyệt đối không để 2 người sửa cùng một file loại này.

## 3. Đề xuất thay đổi / Câu hỏi mở

| # | Người nêu | Nội dung | Trạng thái |
|---|---|---|---|
| Q1 | A | Chốt cách đồng bộ: Git + Drive hay chỉ Drive? | **Đóng.** Dùng GitHub repo, video qua Drive |
| Q3 | A | Cần username GitHub của Quân để mời vào repo | **Đóng.** `Quan06-12` đã là cộng tác viên |
| Q2 | A | Máy B có đủ SQL Server 2022 + SSAS Multidimensional chưa? (chờ B0') | Mở |

## 4. Nhật ký (mới nhất ở trên)

<!-- Mẫu, copy khi thêm mục mới:
### YYYY-MM-DD · A|B · <tên ngắn>
- **Đã làm:**
- **Kiểm tra:** (số liệu đối chiếu với AGENTS.md mục 4)
- **File đã đổi:**
- **Còn dở / rủi ro:**
- **Cần người kia làm:**
-->

### 2026-12-15 · A · B1a: chốt 10 câu hỏi
- **Đã làm:** chạy thử 10 câu nháp trên dữ liệu thật rồi chỉnh lại. Bỏ câu theo khung giờ và thứ (conversion phẳng 6,5–7,0%, không dẫn tới quyết định), thay bằng Q9 "cơ cấu kênh theo quý". Viết lại Q4 thành so sánh A/B công bằng, vì /lander-3 chỉ dùng cho mobile. **Bỏ `Dim_Hour`** khỏi schema. Thêm 3 calculated measure: Cross-sell Rate, Primary Refund Rate, Session Share.
- **Kiểm tra:** mỗi câu có phát hiện bằng số, ghi trong `LO_TRINH_DO_AN.md` mục B2.
- **File đã đổi:** `LO_TRINH_DO_AN.md` (B1, B2, B4, B5, B7, B10), `AGENTS.md` (D8), `README.md`.
- **Còn dở / rủi ro:** B cần đọc và đồng ý bản chốt (B1a là việc của cả hai). Cần đáp án chuẩn đầy đủ (B1c).
- **Cần người kia làm:** B đọc mục B2, có phản đối thì ghi vào mục 3. Sau khi A xong B1b thì B làm B1c.

### 2026-12-15 · A · B0 + tạo repo GitHub
- **Đã làm:** đổi `Dataset` → `2_Dataset`, tạo 6 thư mục nộp bài (dùng `.gitkeep` để giữ thư mục rỗng), viết `.gitignore` và `.gitattributes`. Tạo repo private `Ac-2836/bi-dss-fuzzy-factory` và push commit đầu tiên.
- **Kiểm tra:** 7 CSV có trong repo (`website_pageviews.csv` 57 MB, dưới giới hạn 100 MB của GitHub).
- **File đã đổi:** cấu trúc thư mục, `.gitignore`, `.gitattributes`, AGENTS.md mục 3, TIEN_DO.md.
- **Còn dở / rủi ro:** chưa mời Quân vào repo (Q3).
- **Cần người kia làm:** B gửi username GitHub, chấp nhận lời mời, rồi `git clone https://github.com/Ac-2836/bi-dss-fuzzy-factory.git` và chạy `check_env.ps1`.

### 2026-12-15 · A · Khởi tạo dự án
- **Đã làm:** profile dataset, kiểm tra máy A (đủ công cụ, SSAS ở chế độ Multidimensional). Chốt các quyết định D1–D7. Viết `LO_TRINH_DO_AN.md`, `AGENTS.md`, `TIEN_DO.md`, `check_env.ps1`.
- **Kiểm tra:** mọi số ở AGENTS.md mục 4 được đo trực tiếp trên CSV. Đã thử data mining: phân lớp bị loại (AUC 0,61). Dự báo 28 tuần: SARIMA MAPE 16,5%, LR 24,8% (số thử nhanh).
- **File đã đổi:** 4 file .md, `check_env.ps1` ở thư mục gốc.
- **Còn dở / rủi ro:** chưa làm B0. 10 câu hỏi còn là bản nháp.
- **Cần người kia làm:** B chạy `check_env.ps1` trên máy mình, ghi kết quả vào nhật ký. Đọc AGENTS.md và LO_TRINH_DO_AN.md trước buổi chốt câu hỏi (B1a).
