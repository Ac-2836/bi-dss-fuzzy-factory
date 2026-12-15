# Đáp án chuẩn 10 câu hỏi (B1c)

Tính bằng pandas thẳng từ 7 CSV gốc, **không qua SSIS/SSAS**, để làm mốc kiểm chứng độc lập cho cube (B8), MDX, Excel và Power BI.
Script dựng lại `Fact_Session` đúng theo `3_SSIS/sql/00_design.md` (quy tắc phân kênh D5, cờ phễu, OrderMix, hoàn tiền tách theo vai trò). Mọi tỷ lệ đều là tổng/tổng (D6).

```powershell
python 4_SSAS/mdx/expected/build_expected.py   # khoảng 5 giây, ghi lại toàn bộ file CSV trong thư mục này
```

## Đối soát (`00_reconcile.csv`): 15/15 PASS

Sessions 472.871 · Pageviews 1.188.124 · Bounce 211.640 · Orders 32.313 · Items 40.025 · Revenue 1.938.509,75 · COGS 722.370,25 · Refund 1.731 món / 85.338,69 · 1.096 ngày · Kênh 4/6/9 · OrderMix 17 · Conversion 6,83%.

## File đáp án và con số chính

Tên cột dùng tên measure trong `00_design.md` (viết liền, ví dụ `ConversionRate` = *Conversion Rate*). Tỷ lệ để dạng thập phân (0,0683 = 6,83%).

| Câu | File | Con số để đối chiếu |
|---|---|---|
| Q1 | `Q01_year`, `Q01_quarter`, `Q01_month` | Conversion 4,14% (2012) → 8,44% (2015). Revenue 2014 = 1.075.612,19, gấp 2,74 lần 2013. Tháng đỉnh: 11/2012, 12/2013, 12/2014. Năm 2015 chỉ có 2,5 tháng |
| Q2 | `Q02_channel_group`, `Q02_source`, `Q02_campaign` | Paid Search bsearch brand 8,86% (cao nhất trong nhóm trả phí; Organic bsearch còn cao hơn: 9,05%). socialbook pilot 1,08%, bounce 87,07% |
| Q3 | `Q03_gsearch_nonbrand_device_quarter` | 2015-Q1: desktop 10,68%, mobile 3,74% |
| Q4 | `Q04_gsearch_nonbrand_quarter_device_landing`, `Q04_landing_device_all` | gsearch nonbrand, desktop, 2014-Q3: lander-5 10,34% so với lander-2 8,27%. 2012-Q3 desktop: lander-1 4,73% so với /home 4,28%. /lander-3 chỉ có mobile (79.000 session) |
| Q5 | `Q05_funnel_device` | Tích lũy mobile: 47,2% → 32,2% → 13,6% → 8,1% → 5,7% → 3,1%. Desktop: 58,8% → 49,9% → 23,0% → 16,1% → 13,4% → 8,5% |
| Q6 | `Q06_primary_product_total`, `Q06_primary_product_year` | Mr. Fuzzy 73,2% doanh thu, biên 62,0%. Sugar Panda 67,7%, Mini Bear 67,9% |
| Q7 | `Q07_primary_refund_quarter`, `Q07_quarters_over_8pct` | 4 quý > 8%: Mr. Fuzzy 2012-Q3 8,33%, **2014-Q3 10,61%**; Sugar Panda 2013-Q4 9,00%, 2014-Q1 8,42% |
| Q8 | `Q08_visitor_channel`, `Q08_visitor_total` | Repeat: 66,6% session từ kênh miễn phí (Organic 34,5% + Direct 32,1%); New: 7,9%. Conversion Repeat 7,83% so với New 6,64% |
| Q9 | `Q09_channel_share_quarter`, `Q09_channel_sessions_quarter` | Paid Search 99,1% (2012-Q1) → 76,8% (2015-Q1). Miễn phí 0,9% → 23,2% |
| Q10 | `Q10_crosssell_quarter`, `Q10_primary_x_crosssell_orders`, `Q10_items_by_role` | Cross-sell bắt đầu 2013-Q4 (6,1%), ổn định 33,7–36,0% từ 2014-Q2. AOV 49,99 → cao nhất 64,49 (2014-Q3). Mr. Fuzzy + Mini Bear = 3.126 đơn. Mini Bear: 581 món chính, 4.437 món mua kèm |

**Lưu ý khi đối chiếu với cube:** ngày của doanh thu và hoàn tiền là ngày của **session** (237 đơn đặt qua nửa đêm nên ngày đơn khác ngày session). Q6, Q7, Q10 dùng nhánh Order Mix → Primary Product, tức doanh thu cả đơn gán cho sản phẩm chính.
