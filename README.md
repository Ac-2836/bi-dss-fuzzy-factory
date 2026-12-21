# Đồ án BI-DSS — Maven Fuzzy Factory

Đồ án cuối kỳ môn **BI-DSS** (UIT). Nhóm 2 người: **Khải Hưng** và **Phạm Minh Quân**.
Đồ án xây dựng kho dữ liệu, cube OLAP, báo cáo phân tích và mô hình dự báo cho một cửa hàng thương mại điện tử bán gấu bông, nhằm **hỗ trợ ra quyết định marketing**: nên đổ ngân sách vào kênh nào, thiết bị nào, landing page nào, và doanh thu sắp tới sẽ ra sao.

> **Tài liệu trong repo**
> - [`LO_TRINH_DO_AN.md`](LO_TRINH_DO_AN.md): lộ trình chi tiết từng bước, kết quả giả lập và phân tích rủi ro.
> - [`AGENTS.md`](AGENTS.md): các quyết định đã chốt và quy tắc chung cho người lẫn agent.
> - [`TIEN_DO.md`](TIEN_DO.md): trạng thái hiện tại của từng bước và nhật ký bàn giao.

---

## 1. Tổng quan đồ án

### Yêu cầu của giảng viên

| # | Yêu cầu | Cách nhóm thực hiện |
|---|---|---|
| 1 | SSIS: quá trình chọn và nạp dữ liệu vào kho | Python chuẩn bị dữ liệu (gom 1,19 triệu pageview, phân kênh, gán khóa, tự đối soát) → 1 file phẳng → package SSIS dùng Multicast + Sort tách ra từng dim (snowflake nạp từ cha xuống con) → fact. Không staging, không Lookup (yêu cầu của giảng viên) |
| 2a | Schema star/snowflake, dựng cube | **Snowflake**, 1 fact, cube SSAS Multidimensional |
| 2b | Phân tích thủ công bằng SSAS + Power BI (10 câu hỏi) | Cube Browser trong VS + Power BI kết nối Live tới cube |
| 2c | MDX | 10 file `.mdx` |
| 2d | Pivot table Excel | 1 file Excel, mỗi câu 1 sheet |
| 3 | Data mining, 2 thuật toán | Phân cụm session: **K-Means** và **Agglomerative (Ward)**. Phụ lục: dự báo doanh thu tuần (LR, SARIMA) |
| — | Báo cáo | Tối đa 100 trang, docx + pdf, tiếng Việt |

### Dữ liệu

Dataset của đồ án là **1 file phẳng**, mỗi dòng là 1 session (472.871 dòng, 19/03/2012 → 19/03/2015), tổng hợp từ bộ dữ liệu [Maven Fuzzy Factory](https://mavenanalytics.io/data-playground) (Maven Analytics).

| File | Nội dung |
|---|---|
| `2_Dataset/flat/FuzzyFactory_Raw.csv` | Bản thô, 43 cột, còn ô trống (session không mua, đơn không mua kèm, đơn không hoàn tiền) |
| `3_SSIS/prep/output/FuzzyFactory_Clean.csv` | Bản sạch, 59 cột, tạo bằng `python 3_SSIS/prep/clean_dataset.py`. SSIS đọc file này |

### Kiến trúc

```
Raw ──clean_dataset.py──► Clean ──SSIS──► SQL Server: FuzzyFactoryDW ──► SSAS cube: FuzzyFactory ──┬─► MDX
                                                     │                                              ├─► Pivot Excel
                                                     │                                              └─► Power BI (Live)
                                                     └──► Python notebook (K-Means, Agglomerative) ──► 4 nhóm khách
```

### Snowflake schema

```
                         Dim_ChannelGroup (4)
                               ▲
                         Dim_Source (6)
                               ▲
Dim_Date (1096) ◄──┐     Dim_Campaign (9)
                   │          ▲
Dim_Device (2)  ◄──┼──── FACT_SESSION (472.871) ────► Dim_OrderMix (17) ──► Dim_Product (5)
Dim_VisitorType(2)◄┤
Dim_LandingPage(6)◄┘
```

- **Grain:** mỗi dòng fact là 1 session (1 lượt truy cập).
- **Measures:** số session, pageview, bounce, các bước phễu (products → trang sản phẩm → cart → shipping → billing), đơn hàng, số món, doanh thu, COGS, hoàn tiền.
- **Calculated measures trong cube:** Conversion Rate, Bounce Rate, Revenue/Session, AOV, Gross Margin %, Refund Rate…
- Chi tiết các cột: `LO_TRINH_DO_AN.md` mục B1.

### 10 câu hỏi phân tích (đã chốt)

1. Tăng trưởng lưu lượng, đơn hàng, chuyển đổi, doanh thu theo Năm → Quý → Tháng, và đỉnh mùa vụ
2. Kênh nào hiệu quả nhất khi drill ChannelGroup → Source → Campaign
3. gsearch nonbrand: chuyển đổi desktop so với mobile qua các quý (đặt bid theo thiết bị)
4. A/B test landing page, so sánh công bằng trong cùng kênh, thiết bị và giai đoạn
5. Phễu mua hàng rơi rụng ở bước nào, desktop so với mobile
6. Sản phẩm chính nào dẫn doanh thu, lợi nhuận và biên lợi nhuận
7. Tỷ lệ hoàn tiền từng sản phẩm theo quý, phát hiện quý bất thường
8. Khách quay lại đến từ kênh nào, chuyển đổi so với khách mới
9. Cơ cấu kênh theo quý: mức độ phụ thuộc quảng cáo trả phí
10. Cross-sell: tỷ lệ mua kèm, giá trị đơn trung bình, ma trận sản phẩm chính × mua kèm

Chi tiết kèm phát hiện đã kiểm chứng: `LO_TRINH_DO_AN.md` mục B2.

### Data mining

Phân cụm 472.871 session thành 4 nhóm hành vi (k = 4) bằng 2 thuật toán:

| Thuật toán | Silhouette (mẫu 8.000) | Ghi chú |
|---|---|---|
| K-Means | 0,469 | Chạy trên toàn bộ dữ liệu, chọn để triển khai |
| Agglomerative (Ward) | 0,455 | Chạy trên mẫu, dùng dendrogram kiểm chứng số cụm |

Hai thuật toán thống nhất (ARI 0,754). Nhóm "đi sâu vào phễu" chỉ 15% session nhưng mang 87,5% doanh thu.
Phụ lục: dự báo doanh thu tuần, SARIMA đạt độ chính xác 83,0%, Linear Regression 75,1%.

---

## 2. Cấu trúc repo

```
├─ 1_Report/        Báo cáo docx/pdf · images/ (hình chụp) · drafts/ (bản nháp từng chương)
├─ 2_Dataset/       flat/FuzzyFactory_Raw.csv (dataset thô) · clean/ (bản sạch để nộp, không lên Git) · 7 CSV gốc của Maven (không dùng trong luồng xử lý)
├─ 3_SSIS/          Solution SSIS · prep/ (clean_dataset.py: làm sạch dataset) · sql/ (DDL, script kiểm tra, đặc tả thiết kế)
├─ 4_SSAS/          Project SSAS · mdx/ (Q01–Q10, expected/) · Excel/ · PowerBI/
├─ 5_DataMining/    Notebook phân cụm, notebook dự báo (phụ lục) · outputs/
├─ 6_Videos/        Video demo (chỉ lưu trên Google Drive, không đưa lên Git)
├─ AGENTS.md        Quyết định đã chốt + quy tắc cho agent
├─ CLAUDE.md        Trỏ tới AGENTS.md (để Claude tự nạp)
├─ TIEN_DO.md       Trạng thái từng bước + nhật ký bàn giao
├─ LO_TRINH_DO_AN.md  Lộ trình chi tiết
└─ check_env.ps1    Kiểm tra máy có đủ công cụ chưa
```

---

## 3. Phân công

| | **Khải Hưng (A): Kho dữ liệu & OLAP** | **Phạm Minh Quân (B): Phân tích, Data mining & Báo cáo** |
|---|---|---|
| Thiết kế | Đặc tả cột, hình schema (B1b) | Đáp án chuẩn 10 câu bằng pandas (B1c) |
| ETL | DDL (B2), làm sạch dataset (B3), SSIS (B4–B6) | Dựng lại DW trên máy mình ở mốc S1 |
| OLAP | Cube SSAS + kiểm chứng (B7–B8) | Deploy lại cube trên máy mình ở mốc S2 |
| 10 câu hỏi | Cube Browser + MDX (B9a) | Pivot Excel (B9b), Power BI (B10) |
| Data mining | Đề xuất phân cụm (Q4) | Notebook phân cụm K-Means + Agglomerative (B11), dự báo LR + SARIMA ở phụ lục |
| Báo cáo | Ch.2 SSIS, Ch.3 Cube, phần Browser/MDX của Ch.4 | Khung báo cáo, Ch.1, Ch.4 (Excel/PBI/nhận xét), Ch.5, Ch.6, ráp và xuất PDF |
| Video | SSIS, SSAS, MDX | Excel, Power BI, notebook |
| Ước tính | ≈ 27 giờ | ≈ 25 giờ |

**Làm chung:** chốt 10 câu hỏi (B1a), duyệt chéo báo cáo (B12d), nộp Google Drive (B13).

### Thứ tự và mốc đồng bộ

```
A: B0 → B1b → B2 → SSIS (B3–B6) ──S1──► SSAS (B7–B8) ──S2──► Browser + MDX (B9a) → viết Ch.2–3
                                    │                     │
B: B0' → B1c ─ Data mining (B11) ───┴─ dựng lại DW        └─ Excel (B9b) + Power BI (B10) → ráp báo cáo (B12c)
         └─ khung báo cáo (B12a)
```

- **S1:** DW xong, mọi số đối soát khớp (`AGENTS.md` mục 4). A bàn giao project SSIS, B chạy lại trên máy mình.
- **S2:** cube khớp đáp án chuẩn. A bàn giao project SSAS, B deploy trên máy mình.

Trạng thái thực tế của từng bước xem ở [`TIEN_DO.md`](TIEN_DO.md). File đó mới là nơi cập nhật, README chỉ ghi phân công.

---

## 4. Hướng dẫn làm việc

### Lần đầu (mỗi người làm 1 lần)

1. Clone repo:
   ```powershell
   git clone https://github.com/Ac-2836/bi-dss-fuzzy-factory.git
   ```
2. Kiểm tra máy:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\check_env.ps1
   ```
   Máy cần có: SQL Server 2022, SSAS ở chế độ **Multidimensional**, Visual Studio có extension SSIS + SSAS, SSMS, Power BI Desktop, Excel, Python với pandas, scikit-learn, statsmodels, pyodbc. Thiếu gì thì ghi vào `TIEN_DO.md`.
3. Đọc lần lượt `AGENTS.md` → `TIEN_DO.md` → `LO_TRINH_DO_AN.md` (ít nhất các bước của mình).
4. Người cần push được lên repo phải là cộng tác viên (GitHub → Settings → Collaborators).

### Mỗi phiên làm việc

| Lúc | Việc |
|---|---|
| Bắt đầu | `git pull` → đọc `TIEN_DO.md` xem người kia vừa làm gì và có việc gì cần mình làm |
| Trong khi làm | Chỉ sửa thư mục của mình. **Chụp hình ngay** theo quy ước tên. Kiểm tra kết quả bằng số đối soát |
| Kết thúc | Thêm 1 mục nhật ký vào `TIEN_DO.md` → commit → `git push` |

**Quy ước commit:** `[A] B5: nạp các dim`, `[B] B11: thêm mô hình SARIMA`.

**Tránh xung đột:**
- Mỗi thư mục có một chủ sở hữu (`AGENTS.md` mục 5).
- Các file `.dtsx`, `.pbix`, `.xlsx`, `.docx` **không merge được**, nên không bao giờ để 2 người cùng sửa một file loại này.
- Với `TIEN_DO.md`, chỉ **thêm** mục mới, không sửa mục của người kia.

**Đường dẫn:** thư mục gốc trên 2 máy khác nhau, nên đường dẫn tới CSV trong SSIS (Flat File Connection) (trỏ tới `3_SSIS/prep/output/`) phải sửa lại theo máy sau khi pull.

### Khi làm việc với agent (Claude, Codex, Cursor…)

- Agent tự đọc `AGENTS.md`: Claude thì qua `CLAUDE.md`, các agent khác đọc `AGENTS.md` trực tiếp. Hãy nói rõ cho agent biết **bạn là A hay B** và **đang làm bước nào**.
- Agent **không được tự đổi** các quyết định đã chốt (D1–D8 trong `AGENTS.md`). Muốn đổi thì ghi đề xuất vào `TIEN_DO.md` mục 3, chờ cả 2 người đồng ý.
- Cuối phiên, yêu cầu agent ghi nhật ký vào `TIEN_DO.md`: đã làm gì, số liệu kiểm tra, file đã đổi, việc cần người kia làm.
- Không chấp nhận "xong" khi chưa có số liệu đối chiếu.

### Quy ước chung

- **Tên hình:** `1_Report/images/C<chương>_<số 2 chữ số>_<mô-tả>.png`. Hình cho từng câu hỏi: `C4_Q01_a_browser.png`, `_b_powerbi`, `_c_mdx`, `_d_excel`.
- **Ngân sách trang báo cáo:** mở đầu 7 · Ch.1 9 · Ch.2 18 · Ch.3 10 · Ch.4 42 · Ch.5 10 · Ch.6 3 (tổng 99 trang).
- **Tên gọi:** DW `FuzzyFactoryDW`, SSAS DB `FuzzyFactory_SSAS`, cube `FuzzyFactory`, server `localhost`.

---

## 5. Chạy lại toàn bộ (cho giảng viên và người chấm)

> Phần này sẽ hoàn thiện ở bước B13.

1. Tạo database `FuzzyFactoryDW` trên SQL Server, chạy `3_SSIS/sql/02_create_all.sql`.
2. Chạy `python 3_SSIS/prep/clean_dataset.py` (cần pandas) để làm sạch `2_Dataset/flat/FuzzyFactory_Raw.csv` thành `3_SSIS/prep/output/FuzzyFactory_Clean.csv`.
3. Mở solution trong `3_SSIS/`, sửa đường dẫn Flat File tới `3_SSIS/prep/output/`, chạy package `Load_FuzzyFactoryDW.dtsx`. Kiểm tra bằng `3_SSIS/sql/03_checks.sql`.
4. Mở project trong `4_SSAS/`, Deploy tới `localhost`.
5. Mở `4_SSAS/Excel/*.xlsx` và `4_SSAS/PowerBI/*.pbix`. Hai file này kết nối Live tới cube vừa deploy.
6. Chạy notebook trong `5_DataMining/` (`pip install pyodbc` trước).
