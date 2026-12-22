# AGENTS.md — Bối cảnh chung cho mọi agent của đồ án BI-DSS

> **Mọi agent (Claude, Codex, Cursor…) phải đọc file này đầu mỗi phiên làm việc.** Sau đó đọc `TIEN_DO.md` để biết trạng thái hiện tại. Chi tiết từng bước nằm trong `LO_TRINH_DO_AN.md`.
> File này chỉ chứa những gì **đã chốt**. Muốn đổi điều gì ở đây, ghi đề xuất vào mục "Đề xuất thay đổi" của `TIEN_DO.md`, chờ **cả 2 thành viên** đồng ý rồi mới sửa file này.

## 1. Đồ án là gì

- **Môn:** BI-DSS (UIT). Nhóm 2 người: **Khải Hưng** (người A) và **Phạm Minh Quân** (người B). Mỗi người dùng 1 agent riêng.
- **Yêu cầu của giảng viên:**
  1. SSIS: mô tả quá trình chọn và nạp dữ liệu vào kho.
  2. a) Schema star/snowflake và quá trình dựng cube. b) Phân tích thủ công bằng SSAS + báo cáo Power BI cho **10 câu hỏi**. c) MDX. d) Pivot table Excel.
  3. Data mining: **2 thuật toán**.
- **Báo cáo:** tối đa **100 trang**, nộp cả docx và pdf, viết **tiếng Anh** (chốt 21/12/2026).
- **Nộp:** link Google Drive, chia sẻ cho giảng viên. Thư mục nộp gồm 6 phần: Report, Dataset, SSIS project, SSAS (kèm .pbix, .xlsx, SSAS project), Data mining (Python), Videos (bonus).
- **Đồ án mẫu tham khảo:** đồ án Sephora (môn OLAP). Dùng mẫu để tham khảo cách trình bày, nhưng **không** lặp lại hướng dẫn GUI ở từng câu như mẫu (mẫu dài hơn 220 trang).

## 2. Các quyết định đã chốt (15/12/2026)

| # | Quyết định | Lý do (tóm tắt) |
|---|---|---|
| D1 | Dataset là **1 file phẳng, mỗi dòng 1 session** (tổng hợp từ Maven Fuzzy Factory): bản thô `2_Dataset/flat/FuzzyFactory_Raw.csv` → `3_SSIS/prep/clean_dataset.py` → `FuzzyFactory_Clean.csv`. Hai file cùng 59 cột, script chỉ xử lý giá trị khuyết. **Mọi phần của đồ án chỉ dùng file Clean** (chốt 21/12/2026) | Khóa khớp 100%, đủ cho mọi yêu cầu, báo cáo không có phần tiền xử lý nhiều bảng |
| D2 | **Một bảng fact duy nhất: `Fact_Session`**, mỗi dòng là một session (472.871 dòng) | Phân tích được marketing và phễu chuyển đổi, phù hợp hướng DSS. Nhóm chỉ học star/snowflake, nên không làm galaxy |
| D3 | **Snowflake** có 2 nhánh: `Dim_Campaign → Dim_Source → Dim_ChannelGroup` và `Dim_OrderMix → Dim_Product`. Các dim còn lại phẳng | Phân cấp kênh là phân cấp chặt. OrderMix sửa lỗi mất thông tin về sản phẩm mua kèm |
| D4 | Kênh có **3 tầng** (không có tầng Content vì content và campaign là 1:1). `utm_content` là thuộc tính của Campaign | Đã kiểm tra trên dữ liệu |
| D5 | Phân kênh 4 nhóm: Paid Search (quảng cáo gsearch/bsearch), Paid Social (socialbook), Organic Search (vào từ máy tìm kiếm, không qua quảng cáo), Direct Type-in (gõ thẳng địa chỉ). Cột kênh có sẵn trong dataset | Quy tắc nghiệp vụ, phải trình bày trong báo cáo |
| D6 | Tỷ lệ (conversion, bounce…) luôn là **calculated member** = tổng/tổng | Không bao giờ dùng Avg/Sum trên cột tỷ lệ |
| D7 | Data mining (đổi theo Q4, chốt 20/12/2026): **phân cụm session**, so sánh **K-Means** và **Agglomerative (Ward)**, k = 4, 6 đặc trưng (log số trang, độ sâu phễu, mobile, khách quay lại, kênh trả phí, lander). Notebook `5_DataMining/FuzzyFactory_Clustering.ipynb`. **Không làm mô hình dự báo** (bỏ hẳn 21/12/2026) | Giảng viên hỏi theo khung phân cụm/phân lớp. Phân lớp đã thử và bị loại (AUC 0,58–0,61). Hai thuật toán ra cùng 4 nhóm (ARI 0,754) |
| D9 | **Luật ETL của giảng viên:** SSIS xử lý càng ít càng tốt. Không bảng tạm/staging, không drop/create bảng trong package, không Lookup. Chỉ dùng các khối trong bài lab (**Multicast, Sort**). SSIS đọc thẳng file dataset `FuzzyFactory_Clean.csv` (khóa có sẵn trong file). SSIS: Flat File Source → Multicast → Sort (bỏ trùng theo khóa) → từng Dim, rồi nạp Fact; 4 Data Flow theo thứ tự cha→con (`00_design.md` mục 3). Bảng tạo 1 lần bằng `02_create_all.sql` trong SSMS | Yêu cầu của giảng viên, lớp đã được thông báo (15/12/2026) |
| D8 | **10 câu hỏi đã chốt** ở mục B2 của `LO_TRINH_DO_AN.md`. **Bỏ `Dim_Hour`** (câu theo giờ không có insight) | Mỗi câu đã kiểm chứng trên dữ liệu thật và đều dẫn tới một quyết định (chốt 15/12/2026) |

Schema chi tiết (bảng, cột) xem `LO_TRINH_DO_AN.md` mục B1. Đặc tả cột chính thức: **`3_SSIS/sql/00_design.md`**. **Đây là "hợp đồng" giữa 2 người.** Tên bảng, cột, measure trong file đó không được tự ý đổi.

## 3. Môi trường và tên gọi

- SQL Server 2022: `localhost`. DW: **`FuzzyFactoryDW`** (9 bảng `Dim_*` và `Fact_Session`, không có bảng staging).
- SSAS **Multidimensional**: `localhost`. DB **`FuzzyFactory_SSAS`**, cube **`FuzzyFactory`**.
- Visual Studio 2026 (SSIS + SSAS projects), SSMS 22, Power BI Desktop (kết nối **Live** tới cube), Excel 365, Python 3.11 (pandas, scikit-learn, scipy; cần cài `pyodbc`).
- Driver kết nối: **Microsoft OLE DB Driver for SQL Server (v18)**. Nếu lỗi chứng chỉ thì đặt `Trust Server Certificate = True`.
- SSAS đọc DW: Impersonation = *Use the service account* + cấp login `NT Service\MSSQLServerOLAPService` quyền `db_datareader`.
- Mỗi máy chạy SQL Server và SSAS riêng. DW được dựng lại bằng `02_create_all.sql` (bảng rỗng) → `python 3_SSIS/prep/clean_dataset.py` → chạy package SSIS, cube bằng cách Deploy project SSAS. **Không** copy file database giữa 2 máy.
- **Đồng bộ giữa 2 máy:** repo GitHub **public** `https://github.com/Ac-2836/bi-dss-fuzzy-factory`, nhánh `main`. Repo chứa mọi thứ (cả dataset và hình), **trừ video** (video chia sẻ qua Google Drive) và file build (`bin/`, `obj/`, `.vs/`).
  - **Đầu phiên:** chạy `git pull`.
  - **Cuối phiên:** commit với message có tiền tố `[A]` hoặc `[B]` + bước, ví dụ `[A] B3: nạp staging`, rồi `git push`.
  - Đường dẫn trong project phải là đường dẫn **tương đối**, hoặc ghi chú rõ chỗ cần sửa theo máy (ví dụ đường dẫn Flat File trong SSIS), vì thư mục gốc trên 2 máy khác nhau.

## 4. Số đối soát (dùng để kiểm tra ETL, cube, notebook)

| Chỉ số | Giá trị |
|---|---|
| Sessions | 472.871 |
| Pageviews | 1.188.124 |
| Bounce sessions | 211.640 |
| Orders | 32.313 |
| Items | 40.025 |
| Revenue | 1.938.509,75 |
| COGS | 722.370,25 |
| Refund items / amount | 1.731 / 85.338,69 |
| Số ngày (19/03/2012 → 19/03/2015) | 1.096 |
| Số dòng dim: ChannelGroup / Source / Campaign | 4 / 6 / 9 |
| Số dòng dim: OrderMix / Product | 17 / 5 (4 sản phẩm + dòng `0 = No Order`) |
| Conversion tổng | 6,83% |

Năm 2015 chỉ có 2,5 tháng, so sánh năm phải chú thích.

## 5. Thư mục và quyền sở hữu

| Thư mục | Chủ sở hữu | Nội dung |
|---|---|---|
| `1_Report/` | B (A viết Ch.2–3 và phần Browser/MDX của Ch.4 vào `1_Report/drafts/`) | docx, pdf, `images/`, `drafts/` |
| `2_Dataset/` | Không ai (chỉ đọc) | `flat/FuzzyFactory_Raw.csv` (dataset, 115 MB, trên Git là bản nén `FuzzyFactory_Raw.zip`), `clean/` (bản Clean để nộp, không lên Git). 7 CSV gốc của Maven chỉ để tham khảo, không dùng |
| `3_SSIS/` | **A** | Solution SSIS, `sql/` |
| `4_SSAS/` | **A** (project SSAS, `mdx/`) · **B** (`Excel/`, `PowerBI/`) | |
| `5_DataMining/` | **B** | notebook, `outputs/` |
| `6_Videos/` | Cả hai | |
| `AGENTS.md`, `LO_TRINH_DO_AN.md` | Cả hai (chỉ sửa khi cả 2 đồng ý) | |
| `TIEN_DO.md` | Cả hai (mỗi người ghi vào phần của mình) | |

**Agent không sửa file trong thư mục của người kia.** Cần thay đổi gì ở đó thì ghi yêu cầu vào `TIEN_DO.md`.

## 6. Quy ước

- **Tên hình:** `1_Report/images/C<chương>_<số 2 chữ số>_<mô-tả>.png`. Hình cho 10 câu hỏi: `C4_Q01_a_browser.png`, `C4_Q01_b_powerbi.png`, `C4_Q01_c_mdx.png`, `C4_Q01_d_excel.png`.
- **MDX:** `4_SSAS/mdx/Q01.mdx` … `Q10.mdx`. **Excel:** 1 file, mỗi câu 1 sheet `Q01`…`Q10`.
- **Ngân sách trang:** mở đầu 7 · Ch.1 9 · Ch.2 SSIS 18 · Ch.3 Cube 10 · Ch.4 10 câu 42 · Ch.5 Data mining 10 · Ch.6 3. **Tổng 99.**
- **Chụp hình ngay lúc làm.** Không để dồn đến cuối.
- Trong `LO_TRINH_DO_AN.md`: "[Bạn]" là **người phụ trách bước đó** theo `TIEN_DO.md`, "[Claude]" là **agent của người đó**.

## 7. Quy trình làm việc của agent

1. **Đầu phiên:** đọc `AGENTS.md` → `TIEN_DO.md` → bước liên quan trong `LO_TRINH_DO_AN.md`. Xác định mình đang làm cho người A hay người B.
2. **Trong phiên:** chỉ làm việc thuộc phần của người mình. Không đổi các quyết định D1–D8. Gặp mâu thuẫn hoặc phát hiện mới thì dừng lại, báo cho người dùng, rồi ghi vào `TIEN_DO.md`.
3. **Cuối phiên (bắt buộc):** thêm 1 mục nhật ký vào `TIEN_DO.md` theo mẫu có sẵn: đã làm gì, kết quả kiểm tra (có số liệu), file đã đổi, việc còn dở, việc cần người kia làm.
4. Kết quả phải có bằng chứng: chạy câu kiểm tra và đối chiếu với số ở mục 4. Không ghi "xong" khi chưa kiểm tra.
5. Không chia sẻ, đăng tải hay gửi dữ liệu ra ngoài. Việc chia sẻ Drive cho giảng viên do người thật tự làm.

## 8. Cạm bẫy đã biết

- Flat File Connection phải đặt **Locale = English (United States)**, nếu không máy để vùng Việt Nam sẽ đọc sai dấu chấm thập phân. Source của `Dim_Product` phải tick *Retain null values*.
- `bcp` không mở được đường dẫn có dấu tiếng Việt. Chỉ dùng để thử nhanh, copy file ra thư mục không dấu trước.
- OLE DB Driver 19 bắt mã hóa, dễ gây lỗi chứng chỉ, nên dùng v18.
- File Raw ghi `AdContent` rỗng bằng chữ `NULL` (organic, direct); `clean_dataset.py` đổi thành `none`. SSIS chỉ đọc file Clean.
- Tên campaign `brand`/`nonbrand` có ở cả gsearch lẫn bsearch, nên trong SSAS phải dùng KeyColumns là khóa, không dùng tên.
- Hudson Mini Bear chủ yếu được bán theo kiểu mua kèm (581 đơn mua làm sản phẩm chính, nhưng 5.018 món bán ra). Phân tích theo sản phẩm phải tách vai trò chính và mua kèm.
- Hoàn tiền được gán về ngày của session/đơn hàng, không phải ngày hoàn.
- Data mining: với bài toán **dự đoán** (phân lớp) không dùng pageview hay các cờ phễu làm đặc trưng (rò rỉ nhãn). Phân cụm là mô tả nên được dùng độ sâu phễu.
- SSMS 22 không có Cube Browser, phải dùng tab Browser trong VS.
- File .pbix dùng Live connection, giảng viên không mở được nếu không có SSAS. Báo cáo cần đủ hình, có thêm video demo.
