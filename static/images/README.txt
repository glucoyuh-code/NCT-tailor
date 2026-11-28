Ảnh trên website hiện là hình vẽ SVG tự tạo (placeholder), không phải ảnh chụp có bản quyền.

Khi có ảnh thật của NCT Tailor, hãy thay file và sửa đường dẫn trong template:

1. static/images/hero.jpg
   Dùng trong templates/home.html (banner “Tailored to Perfection”).

2. static/images/category-suits.jpg
   Danh mục Suits trên trang chủ và trang /suits/.

3. static/images/category-shirts.jpg
   Danh mục Shirts trên trang chủ và trang /shirts/.

4. static/images/category-wedding.jpg
   Danh mục Wedding Suits trên trang chủ và trang /weddings/.

5. static/images/brand.jpg
   Ảnh giới thiệu thương hiệu trên trang chủ.

6. static/images/look-1.jpg đến look-4.jpg
   Bốn ảnh lookbook trên trang chủ.

Cách đổi: trong template, sửa src từ images/hero.svg thành images/hero.jpg
(và tương tự với các ảnh khác), rồi xóa dòng <p class="media-note"> cạnh ảnh đó.

Ảnh nên chụp dọc (tỉ lệ khoảng 3:4) cho danh mục và lookbook.
Ảnh hero nên dọc, nền tối hoặc vest navy sẽ hợp banner.
