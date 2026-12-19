# CHƯƠNG 4 (phần của A). PHÂN TÍCH 10 CÂU HỎI: CUBE BROWSER VÀ MDX

> Bản nháp của A (Khải Hưng) cho mục **a) Browser** và **c) MDX** của từng câu. B ghép thêm Power BI, Excel và phần nhận xét quyết định. Mỗi câu MDX nằm trong `4_SSAS/mdx/Qxx.mdx`, chạy trong SSMS trên cube `FuzzyFactory`. Kết quả cả 10 câu đã được so với đáp án chuẩn `4_SSAS/mdx/expected/`: **10/10 khớp**.

> Hình Browser (`C4_Qxx_a_browser.png`) **chưa chụp**: Browser của Visual Studio cần kéo thả field. Cách bố trí cho từng câu ghi ở dòng *Browser* bên dưới.

## Câu 1. Lưu lượng, đơn hàng, tỷ lệ chuyển đổi và doanh thu tăng trưởng thế nào theo thời gian?

**a) Browser** — Rows: Date › Calendar (Year → Quarter). Data: Session Count, Is Order, Conversion Rate, Revenue.

*Hình 4.1a. Cube Browser cho câu 1.* **[CẦN CHỤP: C4_Q01_a_browser.png]**

**c) MDX**

```sql
/* Q1. Luu luong, don hang, ty le chuyen doi va doanh thu tang truong the nao theo Nam -> Quy?
   Ky thuat: hierarchy Calendar, PARALLELPERIOD (cung quy nam truoc).
   Doi chieu: expected/Q01_quarter.csv */
WITH MEMBER [Measures].[Revenue YoY] AS
    IIF( (PARALLELPERIOD([Date].[Calendar].[Year], 1, [Date].[Calendar].CurrentMember), [Measures].[Revenue]) = 0,
         NULL,
         [Measures].[Revenue]
           / (PARALLELPERIOD([Date].[Calendar].[Year], 1, [Date].[Calendar].CurrentMember), [Measures].[Revenue]) - 1 ),
    FORMAT_STRING = "Percent"
SELECT
    { [Measures].[Session Count], [Measures].[Is Order], [Measures].[Conversion Rate],
      [Measures].[Revenue], [Measures].[Revenue YoY] } ON COLUMNS,
    [Date].[Calendar].[Quarter].Members ON ROWS
FROM [FuzzyFactory]
```

*Kỹ thuật:* Hierarchy **Calendar** cho phép đi từ năm xuống quý. Calculated member `Revenue YoY` dùng `PARALLELPERIOD([Date].[Calendar].[Year], 1, CurrentMember)` để lấy **cùng quý năm trước**, rồi tính tỷ lệ tăng trưởng. Các quý 2012 không có năm trước nên trả về NULL.

![Q01 MDX](../images/C4_Q01_c_mdx.png)

*Hình 4.1c. Kết quả MDX câu 1 trong SSMS.*

*Kết quả chính:* Conversion tăng đều từ 3,19% (2012-Q1) lên 8,44% (2015-Q1). Doanh thu mỗi quý năm 2014 cao hơn cùng quý 2013 từ 160% đến 190%. Quý 2015-Q1 vẫn tăng 78,4% so với 2014-Q1.

## Câu 2. Kênh nào hiệu quả nhất khi drill Channel Group → Source → Campaign?

**a) Browser** — Rows: Channel › Channel Hierarchy (drill tới Campaign). Data: Session Count, Is Order, Conversion Rate, Revenue per Session, Bounce Rate, Revenue.

*Hình 4.2a. Cube Browser cho câu 2.* **[CẦN CHỤP: C4_Q02_a_browser.png]**

**c) MDX**

```sql
/* Q2. Kenh nao hieu qua nhat khi drill Channel Group -> Source -> Campaign?
   Ky thuat: DESCENDANTS xuong cap Campaign, ORDER giam dan theo Conversion Rate (BDESC: bo qua cap cha).
   Doi chieu: expected/Q02_campaign.csv */
WITH MEMBER [Measures].[Source] AS [Channel].[Channel Hierarchy].CurrentMember.Parent.Name
     MEMBER [Measures].[Channel Group] AS [Channel].[Channel Hierarchy].CurrentMember.Parent.Parent.Name
SELECT
    { [Measures].[Session Count], [Measures].[Is Order], [Measures].[Conversion Rate],
      [Measures].[Revenue per Session], [Measures].[Bounce Rate], [Measures].[Revenue],
      [Measures].[Source], [Measures].[Channel Group] } ON COLUMNS,
    ORDER( DESCENDANTS([Channel].[Channel Hierarchy].[All], [Channel].[Channel Hierarchy].[Campaign]),
           [Measures].[Conversion Rate], BDESC ) ON ROWS
FROM [FuzzyFactory]
```

*Kỹ thuật:* `DESCENDANTS(..., [Campaign])` lấy toàn bộ 9 campaign ở tầng lá. `ORDER(..., BDESC)` sắp giảm dần theo Conversion Rate và bỏ qua thứ tự cha–con (B = break hierarchy). Hai calculated member `Source` và `Channel Group` lấy tên cha bằng `CurrentMember.Parent.Name` để phân biệt các campaign trùng tên (brand, organic).

![Q02 MDX](../images/C4_Q02_c_mdx.png)

*Hình 4.2c. Kết quả MDX câu 2 trong SSMS.*

*Kết quả chính:* Trong nhóm trả phí, bsearch brand tốt nhất (8,86%, 5,45 USD/session). gsearch nonbrand mang 282.706 session (59,8% lưu lượng) và 1.124.414,21 USD nhưng chỉ chuyển đổi 6,66%. socialbook pilot gần như vô dụng: 1,08%, bounce 87,07%, 0,73 USD/session.

## Câu 3. Với kênh lớn nhất (gsearch nonbrand), tỷ lệ chuyển đổi của desktop và mobile chênh lệch thế nào qua các quý?

**a) Browser** — Filter: Channel = Paid Search › gsearch › nonbrand. Rows: Quarter. Columns: Device Type. Data: Session Count, Is Order, Conversion Rate.

*Hình 4.3a. Cube Browser cho câu 3.* **[CẦN CHỤP: C4_Q03_a_browser.png]**

**c) MDX**

```sql
/* Q3. Voi kenh lon nhat (gsearch nonbrand), conversion cua desktop va mobile chenh lech the nao qua cac quy?
   Ky thuat: WHERE slicer theo campaign, CROSSJOIN measure x thiet bi tren cot.
   Doi chieu: expected/Q03_gsearch_nonbrand_device_quarter.csv */
SELECT
    CROSSJOIN( { [Measures].[Session Count], [Measures].[Is Order], [Measures].[Conversion Rate] },
               [Device].[Device Type].[Device Type].Members ) ON COLUMNS,
    [Date].[Calendar].[Quarter].Members ON ROWS
FROM [FuzzyFactory]
WHERE ( [Channel].[Channel Hierarchy].[Paid Search].[gsearch].[nonbrand] )
```

*Kỹ thuật:* Mệnh đề `WHERE` dùng campaign gsearch nonbrand làm slicer: mọi ô đều chỉ tính trên campaign này. `CROSSJOIN` measure với thiết bị trên trục cột để đặt desktop và mobile cạnh nhau.

![Q03 MDX](../images/C4_Q03_c_mdx.png)

*Hình 4.3c. Kết quả MDX câu 3 trong SSMS.*

*Kết quả chính:* Desktop tăng từ 4,43% (2012-Q1) lên 10,68% (2015-Q1), còn mobile chỉ từ 1,38% lên 3,74%. Khoảng cách nới rộng từ 3,1 lên 6,9 điểm phần trăm, nên nên đặt giá thầu riêng theo thiết bị.

## Câu 4. Trong cùng kênh, cùng thiết bị và cùng giai đoạn, landing page nào thắng trong các đợt A/B test?

**a) Browser** — Filter: Channel = gsearch nonbrand. Rows: Quarter × Device Type × Landing Url. Data: Session Count, Bounce Rate, Conversion Rate.

*Hình 4.4a. Cube Browser cho câu 4.* **[CẦN CHỤP: C4_Q04_a_browser.png]**

**c) MDX**

```sql
/* Q4. Trong cung kenh (gsearch nonbrand), cung thiet bi va cung quy, landing page nao thang trong cac dot A/B test?
   Ky thuat: slicer theo campaign, NON EMPTY CROSSJOIN quy x thiet bi x trang dich.
   Doi chieu: expected/Q04_gsearch_nonbrand_quarter_device_landing.csv */
SELECT
    { [Measures].[Session Count], [Measures].[Bounce Rate], [Measures].[Conversion Rate] } ON COLUMNS,
    NON EMPTY CROSSJOIN( [Date].[Calendar].[Quarter].Members,
                         [Device].[Device Type].[Device Type].Members,
                         [Landing Page].[Landing Url].[Landing Url].Members ) ON ROWS
FROM [FuzzyFactory]
WHERE ( [Channel].[Channel Hierarchy].[Paid Search].[gsearch].[nonbrand] )
```

*Kỹ thuật:* `NON EMPTY CROSSJOIN` của 3 tập (quý × thiết bị × trang đích) chỉ giữ những tổ hợp có session, tức là những trang thật sự được chạy trong từng quý. Slicer giữ cố định kênh để so sánh công bằng.

![Q04 MDX](../images/C4_Q04_c_mdx.png)

*Hình 4.4c. Kết quả MDX câu 4 trong SSMS.*

![Q04 MDX](../images/C4_Q04_c2_mdx.png)

*Hình 4.4c (tiếp). Kết quả MDX câu 4 trong SSMS.*

*Kết quả chính:* Mỗi đợt test, trang mới đều thắng: 2012-Q2 desktop /lander-1 4,32% so với /home 3,67%. 2013-Q1 /lander-2 7,65% so với /lander-1 6,69%. 2014-Q3 /lander-5 10,34% (bounce 34,81%) so với /lander-2 8,27% (bounce 42,42%). /lander-3 chỉ chạy cho mobile, nên conversion thấp (khoảng 3,5%) là do thiết bị chứ không phải do trang.

## Câu 5. Phễu mua hàng rơi rụng nhiều nhất ở bước nào, desktop và mobile khác nhau ra sao?

**a) Browser** — Rows: Device Type. Data: 7 measure Reached… và 6 measure Step: … Rate.

*Hình 4.5a. Cube Browser cho câu 5.* **[CẦN CHỤP: C4_Q05_a_browser.png]**

**c) MDX**

```sql
/* Q5. Pheu mua hang roi rung nhieu nhat o buoc nao, desktop va mobile khac nhau ra sao?
   Ky thuat: calculated member ty le tung buoc (Step: ...) dinh nghia trong MDX Script cua cube.
   Doi chieu: expected/Q05_funnel_device.csv */
SELECT
    { [Measures].[Session Count], [Measures].[Reached Products], [Measures].[Reached Product Page],
      [Measures].[Reached Cart], [Measures].[Reached Shipping], [Measures].[Reached Billing], [Measures].[Is Order],
      [Measures].[Step: Products Rate], [Measures].[Step: Product Page Rate], [Measures].[Step: Cart Rate],
      [Measures].[Step: Shipping Rate], [Measures].[Step: Billing Rate], [Measures].[Step: Order Rate] } ON COLUMNS,
    [Device].[Device Type].[Device Type].Members ON ROWS
FROM [FuzzyFactory]
```

*Kỹ thuật:* Các tỷ lệ bước là calculated member đã định nghĩa trong MDX Script của cube (Chương 3), nên câu truy vấn chỉ cần liệt kê measure. Mỗi tỷ lệ là số session tới bước sau chia số session tới bước trước.

![Q05 MDX](../images/C4_Q05_c_mdx.png)

*Hình 4.5c. Kết quả MDX câu 5 trong SSMS.*

*Kết quả chính:* Bước rơi nhiều nhất ở cả hai thiết bị là từ trang sản phẩm sang giỏ hàng (desktop 46,05%, mobile 42,12%). Mobile thua desktop ở mọi bước, chênh nhiều nhất ở bước vào trang sản phẩm (68,21% so với 84,86%).

## Câu 6. Sản phẩm chính nào dẫn doanh thu, lợi nhuận gộp và biên lợi nhuận?

**a) Browser** — Rows: Order Mix › Primary Product. Data: Is Order, Revenue, Gross Profit, Gross Margin %.

*Hình 4.6a. Cube Browser cho câu 6.* **[CẦN CHỤP: C4_Q06_a_browser.png]**

**c) MDX**

```sql
/* Q6. San pham chinh nao dan doanh thu, loi nhuan gop va bien loi nhuan?
   Ky thuat: TOPCOUNT theo Revenue, calculated member ty trong doanh thu, FORMAT_STRING.
   Doi chieu: expected/Q06_primary_product_total.csv */
WITH MEMBER [Measures].[Revenue Share] AS
    [Measures].[Revenue] / ([Measures].[Revenue], [Order Mix].[Primary Product].[All]),
    FORMAT_STRING = "Percent"
SELECT
    { [Measures].[Is Order], [Measures].[Revenue], [Measures].[Gross Profit],
      [Measures].[Gross Margin %], [Measures].[Revenue Share] } ON COLUMNS,
    TOPCOUNT( [Order Mix].[Primary Product].[Primary Product].Members, 4, [Measures].[Revenue] ) ON ROWS
FROM [FuzzyFactory]
```

*Kỹ thuật:* `TOPCOUNT(..., 4, [Revenue])` lấy 4 sản phẩm có doanh thu cao nhất (loại dòng No Order). Calculated member `Revenue Share` chia doanh thu của sản phẩm cho doanh thu của `[Primary Product].[All]`.

![Q06 MDX](../images/C4_Q06_c_mdx.png)

*Hình 4.6c. Kết quả MDX câu 6 trong SSMS.*

*Kết quả chính:* Mr. Fuzzy chiếm 73,24% doanh thu (1.419.767,82) nhưng có biên lợi nhuận thấp nhất (61,98%). Sugar Panda và Mini Bear đạt khoảng 67,7–67,9%.

## Câu 7. Tỷ lệ hoàn tiền của từng sản phẩm biến động thế nào theo quý? Quý nào bất thường?

**a) Browser** — Rows: Primary Product × Quarter. Data: Is Order, Primary Refund Items, Primary Refund Rate. Filter: Primary Refund Rate > 8%.

*Hình 4.7a. Cube Browser cho câu 7.* **[CẦN CHỤP: C4_Q07_a_browser.png]**

**c) MDX**

```sql
/* Q7. Ty le hoan tien cua tung san pham bien dong the nao theo quy? Quy nao bat thuong (> 8%)?
   Ky thuat: FILTER tren CROSSJOIN san pham x quy.
   Doi chieu: expected/Q07_quarters_over_8pct.csv (toan bo chuoi: Q07_primary_refund_quarter.csv) */
SELECT
    { [Measures].[Is Order], [Measures].[Primary Refund Items], [Measures].[Primary Refund Rate] } ON COLUMNS,
    FILTER( CROSSJOIN( [Order Mix].[Primary Product].[Primary Product].Members,
                       [Date].[Calendar].[Quarter].Members ),
            [Measures].[Primary Refund Rate] > 0.08 ) ON ROWS
FROM [FuzzyFactory]
```

*Kỹ thuật:* `FILTER` trên `CROSSJOIN` sản phẩm × quý giữ lại các cặp có Primary Refund Rate trên 8%. Ô rỗng (sản phẩm chưa ra mắt) tự bị loại vì NULL không lớn hơn 0,08.

![Q07 MDX](../images/C4_Q07_c_mdx.png)

*Hình 4.7c. Kết quả MDX câu 7 trong SSMS.*

*Kết quả chính:* Có 4 quý bất thường: Mr. Fuzzy 2012-Q3 (8,33%) và đặc biệt **2014-Q3 (10,61%, 310 món hoàn)**; Sugar Panda 2013-Q4 (9,00%, ngay quý ra mắt) và 2014-Q1 (8,42%).

## Câu 8. Khách quay lại đến từ kênh nào, và họ chuyển đổi tốt hơn khách mới bao nhiêu?

**a) Browser** — Rows: Visitor Type × Channel Group. Data: Session Count, Session Share, Is Order, Conversion Rate.

*Hình 4.8a. Cube Browser cho câu 8.* **[CẦN CHỤP: C4_Q08_a_browser.png]**

**c) MDX**

```sql
/* Q8. Khach quay lai den tu kenh nao, va ho chuyen doi tot hon khach moi bao nhieu?
   Ky thuat: CROSSJOIN loai khach x nhom kenh; Session Share = ty trong trong tung loai khach.
   Doi chieu: expected/Q08_visitor_channel.csv */
SELECT
    { [Measures].[Session Count], [Measures].[Session Share], [Measures].[Is Order], [Measures].[Conversion Rate] } ON COLUMNS,
    NON EMPTY CROSSJOIN( [Visitor Type].[Visitor Type].[Visitor Type].Members,
               [Channel].[Channel Hierarchy].[Channel Group].Members ) ON ROWS
FROM [FuzzyFactory]
```

*Kỹ thuật:* `CROSSJOIN` loại khách với nhóm kênh. Measure `Session Share` chia cho tổng của `[Channel].[All]` nhưng vẫn giữ loại khách đang xét, nên ra tỷ trọng kênh **trong từng loại khách**. `NON EMPTY` bỏ tổ hợp Repeat × Paid Social không có session.

![Q08 MDX](../images/C4_Q08_c_mdx.png)

*Hình 4.8c. Kết quả MDX câu 8 trong SSMS.*

*Kết quả chính:* Khách mới đến chủ yếu từ quảng cáo (Paid Search 89,43%). Khách quay lại thì 66,6% đến từ kênh miễn phí (Organic 34,51%, Direct 32,10%). Conversion của khách quay lại cao hơn ở mọi kênh, ví dụ Paid Search 8,16% so với 6,72%.

## Câu 9. Doanh nghiệp có đang giảm phụ thuộc vào quảng cáo trả phí không?

**a) Browser** — Rows: Quarter. Columns: Channel Group. Data: Session Share.

*Hình 4.9a. Cube Browser cho câu 9.* **[CẦN CHỤP: C4_Q09_a_browser.png]**

**c) MDX**

```sql
/* Q9. Doanh nghiep co dang giam phu thuoc vao quang cao tra phi? Co cau kenh thay doi the nao theo quy?
   Ky thuat: ty trong so voi tong ([Channel].[All]), them calculated member "Free" tren chieu Channel.
   Doi chieu: expected/Q09_channel_share_quarter.csv */
WITH MEMBER [Channel].[Channel Hierarchy].[All].[Free (Organic + Direct)] AS
    [Channel].[Channel Hierarchy].[Organic Search] + [Channel].[Channel Hierarchy].[Direct Type-in]
SELECT
    { [Channel].[Channel Hierarchy].[Direct Type-in], [Channel].[Channel Hierarchy].[Organic Search],
      [Channel].[Channel Hierarchy].[Paid Search], [Channel].[Channel Hierarchy].[Paid Social],
      [Channel].[Channel Hierarchy].[All].[Free (Organic + Direct)] } ON COLUMNS,
    [Date].[Calendar].[Quarter].Members ON ROWS
FROM [FuzzyFactory]
WHERE ( [Measures].[Session Share] )
```

*Kỹ thuật:* Calculated member **trên chiều Channel** `[Free (Organic + Direct)]` cộng hai nhóm kênh miễn phí. Vì các nhóm có chung mẫu số nên cộng tỷ trọng cũng bằng tỷ trọng của tổng. Measure đặt ở `WHERE`.

![Q09 MDX](../images/C4_Q09_c_mdx.png)

*Hình 4.9c. Kết quả MDX câu 9 trong SSMS.*

*Kết quả chính:* Paid Search giảm từ 99,10% (2012-Q1) xuống 76,77% (2015-Q1). Kênh miễn phí tăng từ 0,90% lên 23,23%.

## Câu 10. Sản phẩm chính nào kéo được món mua kèm nào?

**a) Browser** — Rows: Primary Product. Columns: Cross Sell Product. Data: Is Order.

*Hình 4.10a. Cube Browser cho câu 10.* **[CẦN CHỤP: C4_Q10_a_browser.png]**

**c) MDX**

```sql
/* Q10. San pham chinh nao keo duoc mon mua kem nao? (ma tran so don Primary x Cross-sell)
   Ky thuat: hai thuoc tinh cung chieu Order Mix tren hai truc, NON EMPTY.
   Doi chieu: expected/Q10_primary_x_crosssell_orders.csv (Cross-sell Rate, AOV theo quy: Q10_crosssell_quarter.csv) */
SELECT
    NON EMPTY [Order Mix].[Cross Sell Product].Members ON COLUMNS,
    EXCEPT( [Order Mix].[Primary Product].Members, { [Order Mix].[Primary Product].&[0] } ) ON ROWS   -- bo dong No Order
FROM [FuzzyFactory]
WHERE ( [Measures].[Is Order] )
```

*Kỹ thuật:* Hai thuộc tính của cùng chiều Order Mix đặt trên hai trục tạo thành ma trận. SSAS tự giữ đúng các tổ hợp có thật (auto-exists). `EXCEPT` bỏ dòng No Order. `NON EMPTY` bỏ cột rỗng.

![Q10 MDX](../images/C4_Q10_c_mdx.png)

*Hình 4.10c. Kết quả MDX câu 10 trong SSMS.*

*Kết quả chính:* 24.601 trên 32.313 đơn (76,1%) không mua kèm. Cặp phổ biến nhất là Mr. Fuzzy + Mini Bear (3.126 đơn). Mini Bear chỉ có 581 đơn làm sản phẩm chính nhưng được mua kèm 4.437 lần, tức đây là sản phẩm để bán kèm.
