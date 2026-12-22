# TIẾN ĐỘ & BÀN GIAO

> Agent đọc file này sau `AGENTS.md`. **Cuối mỗi phiên, thêm 1 mục vào "Nhật ký"** (mục mới nhất ở trên cùng). Chỉ sửa trạng thái các bước của người mình.
> Trạng thái: ⬜ chưa làm · 🟨 đang làm · ✅ xong (đã kiểm tra bằng số) · ⛔ bị chặn

## 1. Phân công

**A = Khải Hưng: "Kho dữ liệu & OLAP".** Làm trên máy đã kiểm tra đủ công cụ. Phụ trách toàn bộ đường găng: SSIS → SSAS → Browser/MDX.
**B = Phạm Minh Quân: "Phân tích, Data mining & Báo cáo".** Phụ trách các việc chạy song song được và phần đầu ra cuối: Data mining, Excel, Power BI, ráp báo cáo.

| Bước | Nội dung | Người | Phụ thuộc | Trạng thái |
|---|---|---|---|---|
| B0 | Dựng cấu trúc thư mục, đổi `Dataset` → `2_Dataset` | A | — | ✅ |
| B0' | Kiểm tra máy B (`check_env.ps1`), ghi kết quả vào nhật ký | B | — | ✅ |
| B1a | Chốt 10 câu hỏi | **A + B cùng ngồi** | B0 | ✅ (A chốt, B đã xác nhận) |
| B1b | Đặc tả cột chính thức `3_SSIS/sql/00_design.md` + hình schema | A | B1a | ✅ |
| B1c | Đáp án chuẩn 10 câu bằng pandas (`4_SSAS/mdx/expected/`) | B | B1b | ✅ |
| B2 | Tạo DB và bảng (DDL) | A | B1b | ✅ (còn chụp 2 hình) |
| B3 | Python chuẩn bị dữ liệu: `3_SSIS/prep/prepare_dw.py` → 1 file phẳng `FuzzyFactory_Clean.csv` | A | B2 | ✅ |
| B4–B6 | SSIS: Multicast + Sort tách file phẳng ra từng Dim (cha → con), rồi nạp Fact | A | B3 | ✅ |
| B11 | Data mining: phân cụm K-Means + Agglomerative (D7 mới). Dự báo LR + SARIMA ở phụ lục | B | B0 | ✅ (notebook chạy được; chạy lại trên máy B để đọc từ DW) |
| B12a | Khung báo cáo (bìa, mẫu định dạng, Ch.1, Ch.6 nháp) | B | B1a | ✅ (A dựng lại docx + pdf từ `1_Report/src/`, 21/12) |
| **S1** | **Mốc đồng bộ 1: DW xong, mọi số đối soát khớp.** A bàn giao project SSIS. B chạy lại trên máy mình | A → B | B6 | ✅ (A xong, B chạy lại) |
| B7–B8 | SSAS: dựng cube, deploy, kiểm chứng với đáp án chuẩn | A | S1, B1c | ✅ |
| **S2** | **Mốc đồng bộ 2: cube khớp đáp án chuẩn.** A bàn giao project SSAS. B Deploy trên máy mình | A → B | B8 | ✅ (A xong, B deploy) |
| B9a | 10 câu: Cube Browser + MDX | A | S2 | ✅ MDX (Browser bỏ, A quyết định 19/12) |
| B9b | 10 câu: Pivot Excel | B | S2 | ✅ (10 sheet khớp đáp án chuẩn) |
| B10 | Power BI (4 trang) | B | S2 | ✅ (4 trang, số khớp đáp án chuẩn) |
| B12b | Viết Ch.2, Ch.3 và phần Browser/MDX của Ch.4 vào `1_Report/drafts/` | A | B9a | ✅ nháp + đủ hình |
| B12c | Viết Ch.1, Ch.4 (Excel, Power BI, nhận xét), Ch.5, Ch.6. Ráp toàn bộ, ≤100 trang, xuất PDF | B | B9b, B10, B11, B12b | ✅ (A ráp docx + pdf 21/12, 65 trang) |
| B12d | Duyệt chéo: A đọc phần của B và ngược lại | A + B | B12c | ⬜ |
| B13 | Video: A quay SSIS/SSAS/MDX, B quay Excel/Power BI/notebook. Đóng gói và nộp Drive | A + B | B12d | ⬜ |

**Ước tính khối lượng:** A khoảng 27 giờ, B khoảng 25 giờ.


## 2. Cách 2 máy đồng bộ (đã chốt)

- **GitHub repo (public):** `https://github.com/Ac-2836/bi-dss-fuzzy-factory`, nhánh `main`. Video đồng bộ qua Google Drive. Quy trình pull/push xem AGENTS.md mục 3.
- Quy tắc tránh xung đột: mỗi người chỉ sửa thư mục của mình (AGENTS.md mục 5). `TIEN_DO.md` chỉ **thêm** mục nhật ký, không sửa mục của người kia. Nếu bị conflict ở `TIEN_DO.md` thì giữ cả hai mục.
- File nhị phân (.dtsx của SSIS, .pbix, .xlsx, .docx) không merge được. Tuyệt đối không để 2 người sửa cùng một file loại này.

## 3. Đề xuất thay đổi / Câu hỏi mở

| # | Người nêu | Nội dung | Trạng thái |
|---|---|---|---|
| Q1 | A | Chốt cách đồng bộ: Git + Drive hay chỉ Drive? | **Đóng.** Dùng GitHub repo, video qua Drive |
| Q3 | A | Cần username GitHub của Quân để mời vào repo | **Đóng.** `Quan06-12` đã là cộng tác viên |
| Q2 | A | Máy B có đủ SQL Server 2022 + SSAS Multidimensional chưa? (chờ B0') | Đóng |
| Q4 | A | **Đổi D7:** data mining chuyển sang **2 thuật toán phân cụm session**, gồm K-Means (cô đã dạy) và Agglomerative Hierarchical (Ward, có biểu đồ dendrogram). KNN không dùng được vì là thuật toán phân lớp, cần nhãn; thử dự đoán session có mua hàng thì AUC chỉ 0,578, accuracy 0,933 bằng đúng mức đoán "không mua" cho mọi session. Thử với 6 đặc trưng (log số trang, độ sâu phễu 0–6, mobile, khách quay lại, kênh trả phí, trang lander), k = 4, trên cùng mẫu 8.000 session: silhouette K-Means 0,469 · GMM 0,455 · Agglomerative 0,453 · BIRCH 0,437. Lý do: góp ý từ nhóm đã bảo vệ cho thấy cô hỏi theo khung phân cụm/phân lớp, nhãn và biểu đồ đặc trưng. Phần dự báo LR + SARIMA có thể giữ làm phụ lục. **A đã chọn Agglomerative (20/12)** vì dễ giải thích hơn GMM (GMM giả định phân phối chuẩn, không hợp với 4 đặc trưng 0/1). Kiểm tra thêm trên mẫu 8.000 session: hai thuật toán ra **cùng 4 nhóm** (ARI = 0,754), gồm mobile trả phí vào lander (conv 0%), desktop trả phí vào lander (0%), khách quay lại/vào trang chủ (≈4%), đi sâu phễu (40–49%). Agglomerative chỉ chạy được trên mẫu (toàn bộ 472.871 session cần ~900 GB RAM cho ma trận khoảng cách). Dendrogram: bước nhảy lớn nhất là 99 → 145 (gợi ý 3 cụm), nhóm chọn 4 cụm vì silhouette K-Means k=4 (0,466) cao hơn k=3 (0,422) và tách được mobile/desktop. Script + dendrogram ở `de_xuat/Q4_phan_cum/` (ngoài `5_DataMining/`, B chuyển vào nếu đồng ý) | **Đóng.** B đồng ý 20/12, dự báo LR + SARIMA chuyển xuống phụ lục. Đã sửa D7 |

## 4. Nhật ký (mới nhất ở trên)

<!-- Mẫu, copy khi thêm mục mới:
### YYYY-MM-DD · A|B · <tên ngắn>
- **Đã làm:**
- **Kiểm tra:** (số liệu đối chiếu với AGENTS.md mục 4)
- **File đã đổi:**
- **Còn dở / rủi ro:**
- **Cần người kia làm:**
-->

### 2026-12-22 · A · Xóa 7 CSV gốc của Maven khỏi repo
- **Đã làm:** xóa 7 file CSV gốc trong `2_Dataset/`. Dataset của đồ án chỉ còn file phẳng Raw và Clean.
- **Kiểm tra:** không còn script hay notebook nào đọc 7 file này.
- **File đã đổi:** `2_Dataset/*.csv` (xóa), AGENTS.md (mục 5), README, TIEN_DO.md.
- **Còn dở / rủi ro:** không. Cần lại thì lấy từ lịch sử Git.
- **Cần người kia làm:** không.

### 2026-12-22 · A · File Raw có cùng 59 cột với file Clean
- **Đã làm:** dựng lại `2_Dataset/flat/FuzzyFactory_Raw.csv` với đúng 59 cột, cùng tên và thứ tự như Clean (bản cũ có 43 cột, còn `created_at`). Raw chỉ khác Clean ở ô trống (session không mua, đơn không mua kèm, đơn không hoàn tiền) và chữ `NULL` ở `AdContent`. `clean_dataset.py` giờ chỉ xử lý giá trị khuyết, không thêm hay bỏ cột. Sửa báo cáo mục 1.3, Table 2.1, phụ lục và xuất lại docx/pdf (gộp cả các sửa đổi mới của B).
- **Kiểm tra:** 21/21 PASS; file Clean ra giống hệt từng byte bản cũ, nên kho, cube, MDX, Excel, Power BI không phải chạy lại. PDF 73 trang.
- **File đã đổi:** `2_Dataset/flat/`, `3_SSIS/prep/clean_dataset.py`, `3_SSIS/sql/00_design.md`, `1_Report/src/report.md`, `1_Report/FuzzyFactory_Report.{docx,pdf}`, `.gitignore`, `.gitattributes`, AGENTS.md (D1, mục 5), README, LO_TRINH, TIEN_DO.md.
- **Còn dở / rủi ro:** Raw mới nặng 115 MB, vượt giới hạn 100 MB của GitHub, nên Git chỉ giữ `FuzzyFactory_Raw.zip` (script tự đọc zip khi không có csv).
- **Cần người kia làm:** khi `git pull`, file `FuzzyFactory_Raw.csv` cũ sẽ bị xóa, đó là đúng. Muốn xem csv thì giải nén file zip.

### 2026-12-22 · B · B12: tên giảng viên, bảng không tô màu
- **Đã làm:** đổi tên giảng viên "Đỗ Ngọc Phúc" thành "Đỗ Phúc" trên bìa và lời cảm ơn. Bỏ màu nền ở dòng tiêu đề của mọi bảng, tiêu đề chỉ in đậm (khối code MDX vẫn giữ nền xám).
- **Kiểm tra:** build_report.py chạy được, không còn dòng tô màu D9E2F3; grep không còn "Ngọc Phúc" trong `1_Report/src/`.
- **Duyệt toàn báo cáo:** đối chiếu số liệu Ch.1–6 với `4_SSAS/mdx/expected/` (khớp). Sửa các chỗ còn ghi "3 công cụ" (mục 1.2, 6.1, 4.12) thành 4 công cụ có Cube Browser, thêm Cube Browser vào bảng 1.7, sửa câu Q8 ở 4.9.1.
- **File đã đổi:** `1_Report/src/build_report.py`, `1_Report/src/front.md`, `1_Report/src/report.md`, TIEN_DO.md.
- **Còn dở:** build lại docx/pdf bằng Word. Quyết định 22/12: không làm video.
- **Cần người kia làm:** không.

### 2026-12-21 · B · B12: Cube Browser cho 10 câu (yêu cầu 2b)
- **Đã làm:** dựng lại 10 câu trong tab Browser của `FuzzyFactory.cube` (VS), chụp 10 hình `1_Report/images/C4_Q01..Q10_a_browser.png`. Báo cáo: mỗi câu có mục mới 4.x.1 "SSAS Cube Browser" (các mục cũ dời thành 4.x.2–4.x.5); mục 4.1 thêm Cube Browser vào bảng công cụ và viết lại đoạn "Manual analysis on SSAS"; tóm tắt đổi thành 4 công cụ.
- **Kiểm tra:** số trên Browser khớp đáp án chuẩn cả 10 câu (vd Q1 2014-Q1 46.779 session / 3.069 đơn; Q3 2015-Q1 desktop 10,68%; Q6 Mr. Fuzzy 23.861 đơn, margin 61,98%; Q8 New 394.318 / Repeat 78.553; Q10 Mr. Fuzzy + Mini Bear 3.126). Lưu ý Q3/Q4: trong filter chỉ tick nút lá `nonbrand`, tick cả cha sẽ lấy hết Paid Search.
- **File đã đổi:** `1_Report/images/C4_Q01..Q10_a_browser.png` (mới), `1_Report/src/report.md`, `1_Report/src/front.md`, TIEN_DO.md.
- **Còn dở:** chạy `build_report.py` + `finalize_word.ps1` trên máy có Word để cập nhật docx/pdf; video.
- **Cần người kia làm:** không.

### 2026-12-21 · B · B9b: PivotChart cho 10 sheet Excel
- **Đã làm:** thêm 1 PivotChart cho mỗi sheet Q01–Q10 trong `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx` (combo Q1/Q2/Q6, line Q3/Q4/Q7, column Q5, 100% stacked Q8/Q9/Q10, ẩn field buttons, có tiêu đề). Chụp lại 10 hình `C4_Qxx_d_excel.png` (bảng + biểu đồ). Báo cáo: mục 4.x.3 đổi thành "Excel PivotTable and PivotChart", thêm 1 câu mô tả PivotChart ở 4.1.1.
- **Kiểm tra:** biểu đồ đọc từ chính PivotTable đã khớp đáp án chuẩn; build thử bằng LibreOffice 69 trang.
- **File đã đổi:** `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx`, `1_Report/images/C4_Q01..Q10_d_excel.png`, `1_Report/src/report.md`, TIEN_DO.md.
- **Còn dở:** hình Cube Browser (tab Browser trong VS) cho 10 câu, B chụp rồi chèn vào báo cáo.
- **Cần người kia làm:** không.

### 2026-12-21 · B · Báo cáo: tên môn, bảng tổng kết, phụ lục
- **Đã làm:** sửa tên môn trên bìa và lời cảm ơn thành "Intelligent Applications and Decision Support" (theo báo cáo mẫu cùng lớp). Thêm mục 4.12 "Summary of the answers" (Table 4.3, 10 câu: trả lời, số chính, quyết định). Thêm "APPENDIX. REPRODUCING THE PROJECT" (10 bước dựng lại DW, cube, MDX, Excel, Power BI, notebook). Chỉ sửa `1_Report/src/`.
- **Kiểm tra:** số trong Table 4.3 lấy từ các mục 4.x.4 của báo cáo. Build thử bằng LibreOffice ra 70 trang (Word thường ít trang hơn; bản của A trên Word là 65).
- **File đã đổi:** `1_Report/src/build_report.py`, `1_Report/src/front.md`, `1_Report/src/report.md`, TIEN_DO.md.
- **Còn dở:** chạy `build_report.py` + `finalize_word.ps1` trên máy có Word để cập nhật docx/pdf. Chưa có hình Cube Browser cho 10 câu (yêu cầu 2b).
- **Cần người kia làm:** xem lại tên môn trên bìa.

### 2026-12-21 · A · Hoàn thiện báo cáo: dựng lại docx + pdf
- **Đã làm:** A nhận toàn bộ phần báo cáo còn lại. Không có file docx gốc nên dựng lại từ nguồn markdown: `1_Report/src/front.md` (bìa, lời cảm ơn, tóm tắt, mục lục, danh mục hình/bảng, viết tắt) + `1_Report/src/report.md` (Ch.1–6, tài liệu tham khảo). `build_report.py` (python-docx) tạo `1_Report/FuzzyFactory_Report.docx`, `finalize_word.ps1` (Word) cập nhật mục lục và xuất `FuzzyFactory_Report.pdf`. Sửa 12 lỗi nội dung so với bản PDF của B: Q4 (/lander-4 thua /lander-2 ở 2014-Q1–Q2; ví dụ đổi sang 2012-Q3), Q3 (khoảng 2,2–4,4 lần), Q5 (3 bước hụt lớn nhất), Q9 (đáy 2014-Q1 khi socialbook chiếm 10,9%), Q1, Q7, AOV, Ch.6, mục 1.1, Retain null values. Bổ sung đủ 17 cột mới trong bảng làm sạch, trích dẫn [1]–[7], bỏ hình/bảng trùng ở Ch.2. Đổi tên sheet Excel `Q010` → `Q10`. Cài `pyodbc` và chạy lại notebook để đọc từ DW.
- **Kiểm tra:** PDF 65 trang. Mọi số Q1–Q10 khớp `4_SSAS/mdx/expected/`; code MDX trong báo cáo lấy thẳng từ `Q01–Q10.mdx`. Notebook: "Source: warehouse FuzzyFactoryDW", 472.871 session, 32.313 đơn, ARI 0,754. Mọi tham chiếu "Figure/Table x.y" trong bài đều có chú thích tương ứng.
- **File đã đổi:** `1_Report/{FuzzyFactory_Report.docx,.pdf}`, `1_Report/src/*`, `1_Report/images/` (logo, hình Power BI/Excel lấy từ PDF của B, C5_0x chạy lại), `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx`, `5_DataMining/FuzzyFactory_Clustering.ipynb`, TIEN_DO.md.
- **Còn dở / rủi ro:** `1_Report/drafts/*.md` đã cũ, nguồn chính thức của báo cáo giờ là `1_Report/src/`. Muốn sửa báo cáo thì sửa `src/`, chạy `python -X utf8 1_Report/src/build_report.py` rồi `powershell -File 1_Report\src\finalize_word.ps1` (từ thư mục gốc repo).
- **Cần người kia làm:** không.

### 2026-12-21 · B · B9b + B10: Excel pivot và Power BI
- **Đã làm:** dựng lại DW + cube trên máy B (tạo bảng, chạy SSIS, deploy cube). Làm `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx` (10 sheet Q01–Q10, kết nối cube). Làm `4_SSAS/PowerBI/FuzzyFactory.pbix` (Live tới cube), 4 trang: Growth overview (Q1 + 4 thẻ KPI), Marketing performance (Q2, Q3, Q8, Q9), On-site behaviour (Q4, Q5 desktop/mobile), Products and quality (Q6, Q7 có đường 8%, Q10 ma trận + AOV/cross-sell). Mỗi trang có 3 slicer Year, Device Type, Channel Group. Chụp hình toàn trang và từng câu cho Ch.4.
- **Kiểm tra:** máy B: COUNT Fact_Session = 472.871, SUM(Revenue) = 1.938.509,75. Excel 10/10 sheet khớp `4_SSAS/mdx/expected/`. Power BI: thẻ 473K / 6,83% / 1,94M / 32K; Q5 mobile 145.844 → 4.508 (3,1%), desktop 8,5%; Q6 biên lợi nhuận 61,98% / 62,98% / 67,68% / 67,91%; Q7 Mr. Fuzzy 2014-Q3 10,61%; Q10 Mr. Fuzzy × Mini Bear 3.126, 2014-Q3 AOV 64,49.
- **File đã đổi:** `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx` (đã push trước), `4_SSAS/PowerBI/FuzzyFactory.pbix`, `TIEN_DO.md`.
- **Còn dở / rủi ro:** .pbix dùng Live connection nên giảng viên không mở được nếu không có SSAS; báo cáo có đủ hình. Còn ráp báo cáo docx/pdf (B12c) và video.
- **Cần người kia làm:** không.

### 2026-12-21 · A · Rà IS, AS, MDX sau khi đổi dataset và ngôn ngữ
- **Đã làm:** rà package SSIS (FF_Clean trỏ đúng `3_SSIS/prep/output/FuzzyFactory_Clean.csv`, tên task tiếng Anh), project SSAS (đọc kho, không dính file nguồn), 10 file MDX. Dịch chú thích trong `01_drop_all.sql`, `02_create_all.sql` (bỏ câu "khóa do script Python gán sẵn"), `03_checks.sql`. Vẽ lại 3 sơ đồ sang tiếng Anh: `C1_02_snowflake_schema.png`, `C2_01_etl_flow.png`, `C3_01_snowflake.png`.
- **Kiểm tra:** diff SQL chỉ đổi dòng chú thích. Package, cube, kết quả MDX không đổi nên không cần chạy lại.
- **Còn dở / rủi ro:** 11 hình `C4_Qxx_c_mdx.png` còn chú thích tiếng Việt không dấu ở đầu câu truy vấn; A quyết định **không chụp lại** vì chỉ khác ngôn ngữ chú thích, code và kết quả giữ nguyên.
- **Cần người kia làm:** không.

### 2026-12-21 · A · Dịch Ch.2, Ch.3, Ch.4 (MDX) sang tiếng Anh
- **Đã làm:** dịch `Ch2_SSIS.md`, `Ch3_Cube.md`, `Ch4_Browser_MDX.md` sang tiếng Anh, số viết theo kiểu Anh (472,871; 6.83%) cho khớp Ch.1. Dịch chú thích trong 10 file `4_SSAS/mdx/Q01–Q10.mdx` để khớp với code trong báo cáo.
- **Kiểm tra:** mọi hình vẫn giữ nguyên (7 / 6 / 11 hình). Code MDX không đổi, chỉ đổi chú thích (đã so từng token sau khi bỏ chú thích).
- **Còn dở / rủi ro:** các hình `C4_Qxx_c_mdx.png` chụp lúc chú thích còn tiếng Việt không dấu; nếu hình có lộ phần chú thích thì nên chụp lại.
- **Cần người kia làm:** không. Toàn bộ nháp báo cáo giờ đều bằng tiếng Anh.

### 2026-12-21 · A · Báo cáo viết tiếng Anh
- **Đã làm:** chốt báo cáo viết **tiếng Anh**, bỏ yêu cầu "tiếng Việt" ở `AGENTS.md` mục 1 và `README.md`. Bỏ các yêu cầu B dịch nháp sang tiếng Việt ở các mục nhật ký trước.
- **Còn dở / rủi ro:** nháp của A (`Ch2_SSIS.md`, `Ch3_Cube.md`, `Ch4_Browser_MDX.md`) còn bằng tiếng Việt, cần dịch sang tiếng Anh.
- **Cần người kia làm:** không.

### 2026-12-21 · A · Hợp thức hóa toàn repo: chỉ dùng file Clean, không có dự báo
- **Đã làm:** A được cả nhóm cho quyền sửa mọi file. Xóa phần dự báo của B: `FuzzyFactory_Forecast.ipynb`, `outputs/forecast.csv`, `model_comparison.csv`, `AppendixA_Forecast.md`, 6 hình `PL_0*.png`. Sửa nháp của B: `Ch1_Overview.md` (mục 1.3 viết lại theo file phẳng Raw → Clean, thêm 1.3.1 làm sạch; 1.4 kênh mô tả theo giá trị có sẵn; Hình 1.1; bảng công cụ), `Ch4_Comments.md`, `Ch5_DataMining.md`, `Ch6_Conclusion.md` (bỏ câu dự báo, "prepared in Python"; thay tài liệu statsmodels bằng SciPy), notebook phân cụm dòng 64. Sửa file chung: `00_design.md` (mục 1–2: luồng Raw → Clean, bỏ bảng việc của Python cũ, kênh mô tả theo giá trị), `AGENTS.md` (D1, D5, D7, D9, môi trường, cạm bẫy), `LO_TRINH_DO_AN.md` (A2, A3, A4, B1 kênh, Bước 3, Bước 11), `README.md`, `check_env.ps1` (statsmodels → scipy).
- **Kiểm tra:** rà toàn repo (md, py, ipynb, sql, mdx, ps1): không còn `prepare_dw`, SARIMA, statsmodels, notebook dự báo, phụ lục, tên cột của 6 CSV gốc. Chỉ còn 1 dòng lịch sử trong `LO_TRINH_DO_AN.md` A4 ghi "dự báo: bỏ".
- **Còn dở / rủi ro:** báo cáo viết tiếng Anh; nháp Ch.2, Ch.3, Ch.4 phần MDX của A còn bằng tiếng Việt. 7 CSV gốc vẫn ở `2_Dataset/` để tham khảo; khi nộp Drive chỉ để `flat/` và bản Clean.
- **Cần người kia làm:** pull và đọc lại Ch.1 mục 1.3–1.4 (A đã viết lại).

### 2026-12-21 · A · Bỏ hẳn phần dự báo doanh thu
- **Đã làm:** A quyết định **không làm mô hình dự báo nữa**, kể cả ở phụ lục: data mining chỉ còn phân cụm (K-Means + Agglomerative). Sửa `README.md` (mục mục tiêu, yêu cầu 3, kết quả, cấu trúc repo, phân công) và cheat sheet ôn bảo vệ.
- **Kiểm tra:** `README.md` không còn nhắc dự báo, SARIMA, phụ lục.
- **Còn dở / rủi ro:** `LO_TRINH_DO_AN.md` (bảng mục A, Bước 11) và `AGENTS.md` vẫn còn nội dung dự báo cũ (file chung, chờ cả 2 đồng ý).
- **Cần người kia làm:** xóa `5_DataMining/FuzzyFactory_Forecast.ipynb`, `5_DataMining/outputs/forecast.csv`, `model_comparison.csv`, `1_Report/drafts/AppendixA_Forecast.md`, 6 hình `1_Report/images/PL_0*.png`. Bỏ các câu nhắc dự báo: `Ch4_Comments.md` dòng 8, `Ch5_DataMining.md` dòng 3, `Ch6_Conclusion.md` dòng 32. Việc (1) ở mục "Khép kín vòng dữ liệu" (đổi notebook dự báo sang đọc file Clean) không cần làm nữa.

### 2026-12-21 · A · Xóa prepare_dw.py, sửa README theo luồng Raw → Clean
- **Đã làm:** xóa `3_SSIS/prep/prepare_dw.py` (script cũ đọc 6 CSV gốc, đã được thay bằng `clean_dataset.py`). Sửa `README.md`: mục Dữ liệu (dataset là file phẳng Raw/Clean), sơ đồ kiến trúc, cấu trúc repo, phân công B3, bước chạy lại. Sửa chú thích trong `.gitignore`.
- **Kiểm tra:** code của A không còn đọc 6 CSV gốc; `README.md` không còn nhắc `prepare_dw.py`.
- **Còn dở / rủi ro:** `00_design.md`, `AGENTS.md` (D9), `LO_TRINH_DO_AN.md` vẫn nhắc `prepare_dw.py` (file chung, chờ cả 2 đồng ý). Việc của B ở mục dưới vẫn còn, thêm: `FuzzyFactory_Clustering.ipynb` dòng 64 ghi file Clean "created by prepare_dw.py", đổi thành `clean_dataset.py`.
- **Cần người kia làm:** pull; xem mục "Khép kín vòng dữ liệu" bên dưới.

### 2026-12-21 · A · Khép kín vòng dữ liệu: Raw → Clean, mọi thứ dùng file Clean
- **Đã làm:** A chốt: **dataset của đồ án là file phẳng**, không liên quan tới 6 CSV gốc. Dựng lại bản trước khi làm sạch `2_Dataset/flat/FuzzyFactory_Raw.csv` (472.871 dòng × 43 cột, còn ô trống ở session không mua / đơn không mua kèm / đơn không hoàn tiền, `AdContent` còn chữ `NULL`, chưa có cột ngày, SessionCount, IsBounce, IsOrder, MixName). Viết `3_SSIS/prep/clean_dataset.py`: Raw → `3_SSIS/prep/output/FuzzyFactory_Clean.csv` (điền ô trống, tách ngày, thêm cột dẫn xuất, tự đối soát 21 chỉ số). Đổi `4_SSAS/mdx/expected/build_expected.py` sang đọc file Clean thay cho 6 CSV gốc.
- **Kiểm tra:** `clean_dataset.py` 21/21 PASS, file Clean ra **giống hệt từng byte** bản cũ (nên kho, cube, MDX không cần chạy lại). `build_expected.py` 15/15 PASS, 21 file đáp án không đổi nội dung.
- **File đã đổi:** `2_Dataset/flat/FuzzyFactory_Raw.csv` (mới, 80 MB, có trên GitHub), `3_SSIS/prep/clean_dataset.py` (mới), `4_SSAS/mdx/expected/build_expected.py` và `README.md` cùng thư mục. Bản Clean để nộp vẫn ở `2_Dataset/clean/` (không lên GitHub).
- **Còn dở / rủi ro:** `3_SSIS/prep/prepare_dw.py` (đọc 6 CSV gốc) vẫn còn trong repo, chờ quyết định xóa. `00_design.md`, `AGENTS.md` (D9) vẫn nhắc `prepare_dw.py`; file chung, cần cả 2 đồng ý mới sửa.
- **Cần người kia làm:** (1) `FuzzyFactory_Forecast.ipynb`: nhánh không dùng kho đang đọc `website_sessions.csv`, `orders.csv`; đổi sang đọc `3_SSIS/prep/output/FuzzyFactory_Clean.csv` (cột `WeekStart`, `Revenue`). (2) `Ch1_Overview.md`: mục bộ dữ liệu đang giới thiệu 6 bảng CSV gốc và Hình 1.1 "raw CSV files"; viết lại theo file phẳng giống Ch.2 mục 2.2–2.3. Dòng 111 bỏ "Python (pandas) to prepare a flat file". (3) `Ch6_Conclusion.md` dòng 7 bỏ "Data is prepared in Python". (4) Nháp Ch.1, Ch.5, Ch.6 cần viết tiếng Việt.

### 2026-12-21 · A · Báo cáo: file phẳng là dataset duy nhất
- **Đã làm:** A quyết định báo cáo **không có phần tiền xử lý**: dữ liệu đầu vào chính thức và duy nhất của đồ án là `FuzzyFactory_Clean.csv` (tổng hợp từ Maven Fuzzy Factory). Viết lại Ch.2 mục 2.1–2.3 (bỏ mục "Chuẩn bị dữ liệu bằng Python", thay bằng "Bộ dữ liệu" và "Ý nghĩa các cột"), sửa mục 2.4, 2.6, 2.7. Vẽ lại Hình 2.1 (dataset → DW → cube → báo cáo). Sửa 1 câu ở Ch.3 mục kiểm tra.
- **Kiểm tra:** Ch.2, Ch.3, Ch.4 của A không còn nhắc Python/`prepare_dw.py`/CSV gốc.
- **File đã đổi:** `1_Report/drafts/Ch2_SSIS.md`, `Ch3_Cube.md`, `1_Report/images/C2_01_etl_flow.png`.
- **Còn dở / rủi ro:** file phẳng vẫn có 6 khóa số (DeviceKey, VisitorTypeKey, LandingPageKey, ChannelGroupKey, SourceKey, CampaignKey). A chấp nhận coi đó là cột của dataset.
- **Cần người kia làm:** sửa theo cùng cách ở phần của B: `Ch1_Overview.md` dòng 111 ("Python (pandas) to prepare a flat file") và `Ch6_Conclusion.md` dòng 7 ("Data is prepared in Python"). Lưu ý báo cáo phải viết **tiếng Việt** (AGENTS mục 1), các nháp Ch.1, Ch.5, Ch.6 hiện đang là tiếng Anh. Khi nộp, thư mục Dataset là file phẳng.

### 2026-12-21 · A · Chép file phẳng vào 2_Dataset để nộp
- **Đã làm:** chép `3_SSIS/prep/output/FuzzyFactory_Clean.csv` (135 MB, 472.871 dòng × 59 cột) vào `2_Dataset/clean/` để nộp phần Dataset kèm file mà SSIS đọc. 7 CSV gốc không đổi; các script đọc CSV gốc theo tên file nên không bị ảnh hưởng.
- **Kiểm tra:** bản chép giống hệt bản gốc (so từng byte).
- **File đã đổi:** `.gitignore` chặn `2_Dataset/clean/` (file 135 MB vượt giới hạn 100 MB của GitHub, chỉ nộp qua Drive).
- **Còn dở / rủi ro:** nếu chạy lại `prepare_dw.py` thì phải chép lại, nếu không bản trong `2_Dataset/clean/` sẽ cũ.
- **Cần người kia làm:** khi upload Drive, nhớ lấy `2_Dataset/clean/` từ máy A (repo không có file này).

### 2026-12-20 · B · Q4 chốt: Chương 5 phân cụm, dự báo xuống phụ lục
- **Đã làm:** B đồng ý Q4. Viết `5_DataMining/FuzzyFactory_Clustering.ipynb` (đọc DW, không có thì đọc `FuzzyFactory_Clean.csv`; 6 đặc trưng như đề xuất của A; chọn k; K-Means trên toàn bộ; Agglomerative Ward trên mẫu 8.000 + dendrogram; so sánh silhouette, Davies-Bouldin, ARI; biểu đồ hồ sơ cụm). Nháp `Ch5_DataMining.md`, `PhuLuc_DuBao.md`, `Ch6_KetLuan.md`. Đổi tên hình dự báo `C5_0x` → `PL_0x`. Sửa D7 và mục 8 trong AGENTS.md, ghi chú ở LO_TRINH Bước 11, cập nhật README. Xóa `de_xuat/` (nội dung đã gộp vào notebook) theo yêu cầu của A.
- **Kiểm tra:** notebook chạy hết không lỗi (khoảng 40 giây), đọc đủ 472.871 session, 32.313 đơn. Khớp số của A: silhouette K-Means 0,469, Agglomerative 0,455, ARI 0,754, khoảng cách Ward 99 → 145. Davies-Bouldin 0,866 so với 1,021. 4 cụm K-Means: lander desktop 42,6% (conv 0%), trang chủ/quay lại 21,9% (3,9%), lander mobile 20,4% (0%), đi sâu phễu 15,1% (39,8%, 87,5% doanh thu).
- **Lưu ý:** silhouette tăng tiếp ở k = 6–8 (0,54–0,61) do đặc trưng 0/1; báo cáo đã giải thích lý do vẫn chọn k = 4.
- **File đã đổi:** `5_DataMining/*`, `1_Report/drafts/{Ch5_DataMining,PhuLuc_DuBao,Ch6_KetLuan}.md`, `1_Report/images/C5_0x`, `PL_0x`, AGENTS.md (D7, mục 8), LO_TRINH (Bước 11), README, TIEN_DO.md, xóa `de_xuat/`.
- **Còn dở / rủi ro:** Excel, Power BI (cần cube trên máy B), ráp docx.
- **Cần người kia làm:** A đọc nháp Ch.5 khi duyệt chéo (B12d).

### 2026-12-20 · B · Hướng dẫn Excel/Power BI, nháp Ch.1, nhận xét Ch.4
- **Đã làm:** viết `4_SSAS/Excel/HUONG_DAN_EXCEL.md` và `4_SSAS/PowerBI/HUONG_DAN_POWERBI.md` (bố trí từng câu theo đúng tên measure/hierarchy trong cube, kèm số đối chiếu). Viết nháp `1_Report/drafts/Ch1_TongQuan.md` và `1_Report/drafts/Ch4_NhanXet.md` (nhận xét + quyết định cho 10 câu).
- **Kiểm tra:** mọi số trong 3 file lấy từ `4_SSAS/mdx/expected/` (đã khớp cube 10/10). Giá, giá vốn sản phẩm và ngày bắt đầu mua kèm (25/09/2013) đo lại trên CSV.
- **File đã đổi:** 4 file trên, TIEN_DO.md.
- **Còn dở / rủi ro:** chưa làm file Excel và .pbix (cần cube trên máy B). Chương 5 chờ chốt Q4. Chưa viết Ch.6.
- **Cần người kia làm:** không có.

### 2026-12-20 · A · Q4: chốt thuật toán phân cụm thứ hai
- **Đã làm:** chọn **Agglomerative (Ward)** làm thuật toán thứ hai bên cạnh K-Means (xem mục 3, Q4). Chạy so khớp hai thuật toán và vẽ dendrogram.
- **Kiểm tra:** cùng mẫu 8.000 session, k = 4: silhouette K-Means 0,469, Agglomerative 0,455; ARI giữa hai cách chia 0,754; K-Means chạy trên mẫu và trên toàn bộ dữ liệu cho cùng kết quả (ARI 1,000).
- **Còn dở / rủi ro:** D7 vẫn là LR + SARIMA cho đến khi B đồng ý. `5_DataMining/` là của B nên A không sửa.
- **File đã đổi:** thêm `de_xuat/Q4_phan_cum/` (2 script, `dendrogram.png`, README cách chạy). Đã chạy lại script từ đường dẫn trong repo, ra đúng số trên.
- **Cần người kia làm:** trả lời Q4. Nếu đồng ý, chuyển `de_xuat/Q4_phan_cum/` vào `5_DataMining/` (notebook) rồi xóa thư mục `de_xuat/`.

### 2026-12-19 · A · SSIS: thêm khối CLEAR TABLES để chạy lại được
- **Đã làm:** thêm Execute SQL Task `CLEAR TABLES` đứng đầu Control Flow. Khối này chạy `DELETE FROM` trên 10 bảng, bảng con trước bảng cha (Fact → Campaign → Source → OrderMix → các Dim còn lại), không drop/create bảng. Mục đích là chạy lại package để demo trước cô mà không lỗi trùng khóa (nhóm đã bảo vệ đạt cũng có khối này). Đã sửa `00_design.md` mục 1 và 3, nháp Ch.2 (mục 2.5.2) và hình `C2_04_control_flow.png`.
- **Kiểm tra:** chạy package trong VS lúc kho **đang có sẵn dữ liệu**: cả 5 khối xanh, "Package execution completed with success". Chạy lại `03_checks.sql`: **22/22 PASS**.
- **Đề xuất:** đổi data mining sang 2 thuật toán phân cụm (xem mục 3, Q4).
- **Cần người kia làm:** pull, mở `.slnx`, Start để thấy khối mới. Sau khi chạy lại SSIS thì Process lại cube. Trả lời Q4. Lưu ý: `LO_TRINH_DO_AN.md` dòng 289 ("chạy tay `01_drop_all` + `02_create_all` trước khi chạy lại") giờ không cần nữa; file này của cả hai nên A chưa sửa.

### 2026-12-19 · A · B9a/B12b: bỏ hình Cube Browser
- **Đã làm:** A quyết định không chụp 10 hình Cube Browser (`C4_Qxx_a_browser.png`), vì Browser của VS phải kéo thả bằng tay. Đã gỡ mục a) Browser và các chỗ chờ hình khỏi `1_Report/drafts/Ch4_Browser_MDX.md`. Phần SSAS của mỗi câu là MDX chạy trên cube (hình `C4_Qxx_c_mdx.png`).
- **Kiểm tra:** nháp Ch.2, Ch.3, Ch.4 không còn chỗ **[CẦN CHỤP]**.
- **Cần người kia làm:** khi ráp Ch.4, mỗi câu gồm b) Power BI, c) MDX, d) Excel; không có mục a). Không cần chờ hình Browser.

### 2026-12-19 · A · B12b: bổ sung hình Ch.2, Ch.3
- **Đã làm:** chụp trong VS/SSMS: `C2_03` (Flat File Connection, trang General + Advanced), `C2_06` (Sort editor), `C2_07` (Data Flow LEVEL 2, LEVEL 3, LOAD FACT), `C2_08` (kết quả `03_checks.sql`). Vẽ bằng Python: `C2_01_etl_flow.png` (luồng CSV → file phẳng → DW) và `C3_01_snowflake.png` (lược đồ snowflake). Bỏ hình "Database Diagram" riêng của Ch.2 vì trùng Hình 3.1, đánh lại số Hình 2.1–2.7. Ch.2 và Ch.3 không còn chỗ **[CẦN CHỤP]**.
- **Kiểm tra:** `03_checks.sql` chạy lại trên localhost: **22/22 PASS**.
- **Lưu ý:** sơ đồ DSV tự động trong VS vẽ đường Fact → Dim_Device chồng lên Dim_Date nên dễ hiểu nhầm, vì vậy Hình 3.1 được vẽ lại bằng code (không lưu thay đổi bố cục DSV).
- **Còn dở:** 10 hình Cube Browser (`C4_Qxx_a_browser.png`) phải kéo thả bằng tay trong tab Browser của VS.
- **Cần người kia làm:** không có.

### 2026-12-19 · A · B7–B9a: cube SSAS + 10 câu MDX, mốc S2
- **Đã làm:** project `4_SSAS/FuzzyFactory_SSAS/` (mở `FuzzyFactory_SSAS.slnx`): 6 dimension (Date, Channel, Device, Visitor Type, Landing Page, Order Mix), 2 measure group (18 measure Sum + Unique Users Distinct Count), 18 calculated measure trong `4_SSAS/mdx/00_calculations.mdx` (đúng `00_design.md` mục 6). Deploy bằng VS: 0 lỗi, 0 cảnh báo. 10 file `4_SSAS/mdx/Q01.mdx` … `Q10.mdx`, chạy và chụp trong SSMS (`C4_Qxx_c_mdx.png`). Hình Ch.3: `C3_02`–`C3_06`.
- **Kiểm tra:** tổng trên cube khớp mục 4 AGENTS.md (Sessions 472.871, Pageviews 1.188.124, Bounce 211.640, Orders 32.313, Items 40.025, Revenue 1.938.509,75, COGS 722.370,25, Refund 1.731 / 85.338,69, Conversion 6,83%). 10 câu MDX so với `4_SSAS/mdx/expected/`: **10/10 PASS**.
- **Còn dở:** hình Cube Browser (`C4_Qxx_a_browser.png`) chưa chụp. Bản nháp `1_Report/drafts/Ch2_SSIS.md`, `Ch3_Cube.md`, `Ch4_Browser_MDX.md` đã viết; các hình còn thiếu được đánh dấu **[CẦN CHỤP]** trong bản nháp (C2_01, C2_03, C2_06, C2_07, C2_08, C3_01, 10 hình Browser).
- **Cần người kia làm (S2):** pull → trong SSMS cấp quyền đọc DW cho tài khoản SSAS (`NT Service\MSSQLServerOLAPService`, `db_datareader` trên `FuzzyFactoryDW`) → mở `4_SSAS/FuzzyFactory_SSAS/FuzzyFactory_SSAS.slnx` → Start (Deploy + Process) → làm Excel/Power BI. Tên measure/hierarchy dùng đúng như trong cube (ví dụ `[Channel].[Channel Hierarchy]`, `[Order Mix].[Primary Product]`).

### 2026-12-19 · A · B4–B6: package SSIS, mốc S1
- **Đã làm:** project `3_SSIS/FuzzyFactory_SSIS/` (mở bằng `FuzzyFactory_SSIS.slnx`), package `Load_FuzzyFactoryDW.dtsx`: 4 Data Flow `LOAD DIM LEVEL 1 → 2 → 3 → LOAD FACT`, mỗi luồng Flat File Source → Multicast → Sort (bỏ trùng theo khóa) → OLE DB Destination (fast load, CHECK_CONSTRAINTS). Không Lookup, không Execute SQL Task.
- **Kiểm tra:** chạy trong VS (Start) thành công, `03_checks.sql` **22/22 PASS**, 0 FK untrusted.
- **Cần người kia làm (S1):** pull → SSMS: `CREATE DATABASE FuzzyFactoryDW` + chạy `02_create_all.sql` → `python 3_SSIS/prep/prepare_dw.py` → mở `.slnx`, sửa đường dẫn của connection `FF_Clean` theo máy mình → Start → chạy `03_checks.sql`.

### 2026-12-15 · A · B3 (sửa): 1 file phẳng cho Multicast + Sort
- **Lý do:** giảng viên chỉ cho dùng các khối trong bài lab (Multicast, Sort). Bản trước (10 file, SSIS chỉ Source → Destination) không dùng 2 khối này.
- **Đã làm:** `prepare_dw.py` giờ ghi 1 file phẳng `FuzzyFactory_Clean.csv` (472.871 dòng × 59 cột). Thêm 19 kiểm tra: mỗi khóa Dim có đúng 1 bộ thuộc tính, để Sort bỏ trùng theo khóa ra đúng bảng. Viết thiết kế package ở `00_design.md` mục 3, viết lại LO_TRINH Bước 4–6.
- **Kiểm tra:** script toàn PASS. Giả lập Multicast + Sort bằng pandas, nạp bằng bcp có bật CHECK_CONSTRAINTS: `03_checks.sql` 22/22 PASS, mọi FK trusted. Đã trả DW về bảng rỗng.
- **File đã đổi:** `3_SSIS/prep/prepare_dw.py`, `3_SSIS/sql/00_design.md`, AGENTS (D9), LO_TRINH, README.
- **Cần người kia làm:** không có. Tên bảng, cột không đổi.

### 2026-12-15 · A · D9 + B3: luật ETL của giảng viên, chuẩn bị dữ liệu bằng Python
- **Luật mới từ giảng viên (D9):** không bảng tạm/staging, không drop/create bảng trong package, không Lookup, SSIS xử lý càng ít càng tốt; chuẩn bị dữ liệu trước bằng Python.
- **Đã làm:** viết `3_SSIS/prep/prepare_dw.py` (gom pageview, phân kênh, gán khóa thay thế, ghép đơn hàng, tự đối soát) ghi 10 CSV sạch vào `3_SSIS/prep/output/` (không commit, chạy lại ~10 giây). Bỏ 8 bảng `stg_*` và IDENTITY khỏi DDL. Viết lại `00_design.md` mục 1–2 và LO_TRINH Bước 2–6.
- **Kiểm tra:** script in 22/22 PASS. Thử nạp 10 file bằng bcp vào DW: `03_checks.sql` 22/22 PASS, 0 dòng fact mồ côi. Sau đó đã xóa và tạo lại bảng rỗng để chờ SSIS nạp.
- **File đã đổi:** `3_SSIS/prep/*`, `3_SSIS/sql/*`, AGENTS (D9, mục 3, mục 8), LO_TRINH, README, `.gitignore`.
- **Còn dở / rủi ro:** chưa dựng package SSIS (B4–B6). Tên bảng, cột, measure **không đổi**, nên B1c không bị ảnh hưởng.
- **Cần người kia làm:** B đọc D9 trong AGENTS.md. Khi dựng lại DW ở mốc S1: chạy `02_create_all.sql` → `prepare_dw.py` → package SSIS.

### 2026-12-15 · B · B1c đáp án chuẩn + B11 notebook dự báo
- **Đã làm:** viết `4_SSAS/mdx/expected/build_expected.py`: dựng lại Fact_Session bằng pandas theo đúng `00_design.md`, đối soát, rồi xuất 21 file đáp án `Q01`…`Q10` kèm `README.md` tóm tắt số cần đối chiếu. Viết `5_DataMining/FuzzyFactory_Forecast.ipynb` (EDA, phân rã, ADF, ACF/PACF, LR, SARIMA chọn bằng AIC trên 72 cấu hình, Ljung-Box, so với 2 mốc ngây thơ, dự báo 12 tuần). Notebook tự đọc DW nếu kết nối được, không thì đọc CSV (`DATA_SOURCE = "auto"`).
- **Kiểm tra:** `00_reconcile.csv` 15/15 PASS với AGENTS.md mục 4. 10 phát hiện ở LO_TRINH mục B2 đều khớp số (chi tiết trong `expected/README.md`). Notebook Restart & Run All không lỗi (khoảng 4,5 phút, phần lớn là lưới SARIMA), tổng doanh thu tuần = 1.938.509,75. Chuỗi 155 tuần, train 127, test 28. Kết quả test: **SARIMA(0,1,1)(0,1,0)52 MAPE 16,96% (độ chính xác 83,04%)**, LR 24,94% (75,06%), Naive 28,14%, Seasonal naive 58,83%. Ljung-Box phần dư p = 0,65 / 0,73 / 0,74 (lag 4/8/12). Dự báo 16/03 → 01/06/2015: tổng khoảng 421 nghìn USD.
- **Phát hiện nhỏ:** ở Q2, Organic Search bsearch (9,05%) còn cao hơn bsearch brand (8,86%), nên câu "bsearch brand tốt nhất" cần ghi rõ là trong nhóm trả phí. SARIMA dự báo cao hơn thực tế khoảng 11% tổng 28 tuần test (lệch ở 02–03/2015).
- **File đã đổi:** `4_SSAS/mdx/expected/*`, `5_DataMining/FuzzyFactory_Forecast.ipynb`, `5_DataMining/outputs/{forecast,model_comparison}.csv`, `1_Report/images/C5_01`…`C5_06`.
- **Còn dở / rủi ro:** chưa chạy notebook với DW (chờ S1, cần `pip install pyodbc`). Chưa chạy `check_env.ps1` trên máy B (B0'). Chưa xác nhận 10 câu hỏi (B1a).
- **Cần người kia làm:** A dùng `4_SSAS/mdx/expected/` để kiểm chứng cube ở B8. Lưu ý doanh thu và hoàn tiền gán theo ngày session (237 đơn đặt qua nửa đêm).

### 2026-12-15 · A · B1b + B2: đặc tả cột, tạo DB
- **Đã làm:** viết `3_SSIS/sql/00_design.md` (hợp đồng tên bảng, cột, measure, hierarchy, quy tắc phân kênh) và 3 script: `01_drop_all.sql`, `02_create_all.sql`, `03_checks.sql` (đối soát tự in PASS/FAIL). Tạo DB `FuzzyFactoryDW` trên máy A. Vẽ `1_Report/images/C1_02_snowflake_schema.png`.
- **Thay đổi thiết kế nhỏ:** `Dim_Product` thêm dòng `0 = No Order` (5 dòng), để nhánh snowflake OrderMix → Product không bị FK NULL khi SSAS xử lý. `OrderMixKey = primary × 10 + cross-sell` (0 = No Order). Mọi cột measure dùng INT, không dùng TINYINT (SSAS dễ tràn số khi cộng dồn).
- **Kiểm tra:** chạy drop → create 2 lần liên tiếp không lỗi. Có 18 bảng và 9 FK đúng sơ đồ. `03_checks.sql` chạy được (đang FAIL vì bảng rỗng, đúng như mong đợi).
- **File đã đổi:** `3_SSIS/sql/*`, hình schema, AGENTS.md mục 4, LO_TRINH (B1, B5), README.
- **Còn dở / rủi ro:** chưa chụp `C2_01_create_db.png` và `C2_02_db_diagram.png` trong SSMS.
- **Cần người kia làm:** B dùng `00_design.md` để làm đáp án chuẩn (B1c). Khi dựng lại DW ở mốc S1, chạy `CREATE DATABASE FuzzyFactoryDW` rồi chạy package SSIS.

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

### 2026-12-15 · B · B0' kiểm tra máy + B1a xác nhận 10 câu
- **Đã làm:** chạy check_env.ps1 trên máy B. Đọc và đồng ý 10 câu ở LO_TRINH mục B2.
- **Kiểm tra:** SSAS Multidimensional 16.0, VS SSIS/SSAS True/True, Python 3.14.8, đủ pandas/sklearn/statsmodels/matplotlib/pyodbc.
- **File đã đổi:** TIEN_DO.md.
- **Còn dở / rủi ro:** không.
- **Cần người kia làm:** A xem đề xuất sửa câu chữ Q2 ở mục 3.