# CHƯƠNG 4 (phần của B). NHẬN XÉT VÀ QUYẾT ĐỀ XUẤT CHO 10 CÂU

> Bản nháp của B. Khi ráp, mỗi câu ở Ch.4 gồm: **b) Power BI**, **c) MDX** (nháp của A ở `Ch4_Browser_MDX.md`), **d) Excel**, rồi tới đoạn **Nhận xét** dưới đây. Số liệu lấy từ `4_SSAS/mdx/expected/` (đã khớp cube 10/10). Mỗi đoạn khoảng 4–6 câu để giữ ngân sách khoảng 4 trang/câu.

## Câu 1. Tăng trưởng theo thời gian

Doanh nghiệp tăng trưởng rất nhanh: doanh thu năm 2013 đạt 393.248 USD, năm 2014 đạt 1.075.612 USD (gấp 2,74 lần). Tăng trưởng đến từ cả lưu lượng (session năm 2014 gấp 2,07 lần năm 2013) lẫn chất lượng, vì tỷ lệ chuyển đổi tăng đều từ 4,14% (2012) lên 6,60% (2013), 7,22% (2014) và 8,44% (quý 1/2015). Năm nào doanh thu cũng đạt đỉnh vào tháng 11–12 (tháng 11/2012, tháng 12/2013, tháng 12/2014). Năm 2015 chỉ có dữ liệu đến 19/03 nên không so sánh cả năm được; so cùng kỳ thì quý 1/2015 vẫn tăng 78,4% so với quý 1/2014.
**Quyết định:** chuẩn bị tồn kho và tăng ngân sách quảng cáo từ giữa tháng 11. Mức tăng cụ thể cho mùa lễ có thể lấy từ mô hình ở Chương 5.

## Câu 2. Hiệu quả kênh

Paid Search mang 80,1% lưu lượng (378.858 session) và 79,7% doanh thu, nhưng tỷ lệ chuyển đổi (6,82%) thấp hơn hai kênh miễn phí là Organic Search (7,51%) và Direct Type-in (7,15%). Đi sâu xuống campaign, bsearch brand là campaign tốt nhất **trong nhóm trả phí** (8,86%, 5,45 USD/session). gsearch nonbrand là campaign lớn nhất (282.706 session, 59,8% lưu lượng) với chuyển đổi 6,66%. Paid Social kém nhất: socialbook pilot chỉ chuyển đổi 1,08%, bounce 87,07%, và mỗi session mang về 0,73 USD, bằng chưa tới 1/5 mức trung bình.
**Quyết định:** dừng socialbook pilot, giữ desktop_targeted ở mức thử nghiệm (5,15%), và ưu tiên ngân sách cho các campaign brand.

## Câu 3. gsearch nonbrand theo thiết bị

Trên campaign lớn nhất, desktop chuyển đổi tốt hơn mobile từ 2,5 đến 4,3 lần ở mọi quý. Qua 3 năm, chuyển đổi của desktop tăng từ 4,43% (quý 1/2012) lên 10,68% (quý 1/2015), còn mobile chỉ tăng từ 1,38% lên 3,74%. Vì vậy khoảng cách tuyệt đối nới rộng từ 3,1 lên 6,9 điểm phần trăm. Từ quý 2/2014, mobile gần như dừng cải thiện (3,5–3,9%), trong khi desktop vẫn tăng.
**Quyết định:** đặt giá thầu theo thiết bị: tăng giá thầu desktop, giảm giá thầu mobile cho tới khi trải nghiệm mobile được cải thiện (xem Câu 5).

## Câu 4. A/B test landing page

So sánh tổng thể dễ dẫn tới kết luận sai: /lander-3 chỉ phục vụ mobile nên có chuyển đổi 3,39%, thấp hơn mọi trang khác, nhưng nguyên nhân là thiết bị chứ không phải trang. Khi so công bằng trong cùng campaign gsearch nonbrand, cùng thiết bị desktop và cùng quý, /lander-1 thắng /home ở quý 3/2012 (4,73% so với 4,28%, bounce 47,9% so với 55,9%). /lander-5 thắng /lander-2 ở quý 3/2014 (10,34% so với 8,27%, bounce 34,8% so với 42,4%). Sau mỗi đợt thử, doanh nghiệp đã chuyển toàn bộ lưu lượng sang trang thắng, và dữ liệu xác nhận đó là quyết định đúng.
**Quyết định:** giữ /lander-5 làm trang đích desktop. Mọi đợt A/B test sau phải so sánh trong cùng kênh, thiết bị và giai đoạn.

## Câu 5. Phễu mua hàng

Bước rơi rụng nhiều nhất ở cả hai thiết bị là từ trang sản phẩm vào giỏ hàng: chỉ 46,0% (desktop) và 42,1% (mobile) người xem sản phẩm bấm thêm vào giỏ. Mobile kém desktop ở mọi bước, chênh lệch lớn nhất ở bước Products → trang sản phẩm (68,2% so với 84,9%), bước giỏ hàng → giao hàng (59,6% so với 70,1%) và giao hàng → thanh toán (70,7% so với 83,0%). Cộng dồn lại, 100 session desktop cho 8,5 đơn, còn 100 session mobile chỉ cho 3,1 đơn.
**Quyết định:** ưu tiên làm lại trang danh sách sản phẩm và các bước thanh toán trên mobile. Trang sản phẩm trên cả hai thiết bị cần thử nghiệm để tăng tỷ lệ thêm vào giỏ.

## Câu 6. Sản phẩm chính

Mr. Fuzzy chiếm 73,2% doanh thu (1.419.768 USD) và 74% số đơn, nhưng có biên lợi nhuận gộp thấp nhất (62,0%). Sugar Panda (67,7%) và Mini Bear (67,9%) có biên cao hơn khoảng 6 điểm phần trăm nhưng còn chiếm tỷ trọng nhỏ (9,3% và 1,0% doanh thu). Biên của Mr. Fuzzy tăng nhẹ từ 61,0% (2012) lên 62,4% (2014), nhờ đơn có thêm món mua kèm có biên cao hơn.
**Quyết định:** tiếp tục dựa vào Mr. Fuzzy để có doanh thu, nhưng dành thêm vị trí hiển thị và quảng cáo cho Sugar Panda để nâng biên lợi nhuận chung.

## Câu 7. Tỷ lệ hoàn tiền

Tỷ lệ hoàn tiền của Mr. Fuzzy thường ở mức 3–7% mỗi quý, nhưng có hai quý vượt ngưỡng 8%: quý 3/2012 (8,33%) và đặc biệt quý 3/2014 (10,61%, 310 món bị hoàn). Ngay quý sau, tỷ lệ giảm về 3,30%, cho thấy đây là một sự cố có nguyên nhân cụ thể (ví dụ một lô hàng lỗi) và đã được khắc phục. Sugar Panda cũng vượt 8% trong hai quý đầu sau khi ra mắt (9,00% và 8,42%).
**Quyết định:** đặt ngưỡng cảnh báo hoàn tiền 8% theo quý cho từng sản phẩm. Với sản phẩm mới ra mắt, kiểm tra chất lượng kỹ hơn trong 2 quý đầu.

## Câu 8. Khách quay lại

Khách quay lại chiếm 16,6% số session nhưng có tỷ lệ chuyển đổi cao hơn (7,83% so với 6,64%) và mang lại 4,74 USD/session so với 3,97 USD của khách mới. Quan trọng hơn, 66,6% session của khách quay lại đến từ kênh miễn phí (Organic 34,5%, Direct 32,1%), trong khi với khách mới con số này chỉ là 7,9%. Như vậy khách đã biết thương hiệu thường tự tìm lại website mà không cần quảng cáo.
**Quyết định:** không cần trả tiền quảng cáo để kéo lại khách cũ. Có thể loại tập khách đã mua khỏi đối tượng quảng cáo trả phí để tiết kiệm ngân sách.

## Câu 9. Mức độ phụ thuộc quảng cáo trả phí

Tỷ trọng session từ Paid Search giảm từ 99,1% (quý 1/2012) xuống 76,8% (quý 1/2015). Trong cùng giai đoạn, hai kênh miễn phí tăng từ 0,9% lên 23,2%. Xu hướng này đều đặn qua các quý, chỉ bị nhiễu ở những quý chạy thử socialbook (quý 1/2014 chiếm 10,9%). Lưu lượng miễn phí ngày càng lớn là dấu hiệu thương hiệu đang mạnh lên.
**Quyết định:** theo dõi tỷ trọng kênh miễn phí như một chỉ số sức khỏe thương hiệu. Khi tỷ trọng này tăng, có thể giảm dần ngân sách cho các campaign brand mà không mất nhiều lưu lượng.

## Câu 10. Mua kèm (cross-sell)

Tính năng mua kèm bắt đầu từ cuối tháng 9/2013. Tỷ lệ mua kèm tăng nhanh lên khoảng 35% số đơn từ quý 2/2014 và ổn định ở mức 33,7–36,0%. Nhờ đó, giá trị đơn trung bình (AOV) tăng từ 49,99 USD lên cao nhất 64,49 USD (quý 3/2014). Cặp phổ biến nhất là Mr. Fuzzy + Mini Bear (3.126 đơn). Mini Bear chủ yếu được bán theo kiểu mua kèm: 4.437 món mua kèm so với 581 món bán làm sản phẩm chính.
**Quyết định:** dùng Mini Bear làm sản phẩm gợi ý mua kèm mặc định cho mọi sản phẩm chính, thay vì quảng cáo Mini Bear như một sản phẩm độc lập.
