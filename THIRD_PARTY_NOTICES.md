# Mã nguồn bên thứ ba

## SamurAIGPT/ai-tryon

- Nguồn: https://github.com/SamurAIGPT/ai-tryon (commit `4d1d07f`, đọc ngày 29/11/2026)
- Giấy phép: **MIT**. README của dự án ghi "MIT Licensed". Repo không có file `LICENSE`
  riêng (và `package.json` đặt `"private": true`), nên không có dòng bản quyền cụ thể;
  bản quyền thuộc các tác giả của SamurAIGPT/ai-tryon.

Phần đã chuyển thể sang JavaScript thuần trong `static/js/tryon.js` (không chép nguyên văn,
vì bản gốc là React/Next.js):

| File gốc | Phần dùng lại |
|---|---|
| `src/app/page.js` | Luồng `handleUpload` (chọn file → cập nhật ảnh → xóa kết quả cũ), nút xóa ảnh, các trạng thái `personImage` / `resultImage` / `generatingStatus` / `generatingError`, khối "Input Photos" nổi trên ảnh kết quả, `handleDownload` (blob → thẻ `<a download>`), giới hạn "PNG, JPG up to 10MB", ô kết quả tỉ lệ 4:5 |
| `src/app/api/upload/route.js` | Ý tưởng nhánh dự phòng: đọc ảnh thành data URL (base64). Ở NCT Tailor việc này làm ngay trên trình duyệt, ảnh không gửi lên máy chủ |

Không dùng: MuAPI, NextAuth, Stripe, Prisma, credits, polling `/api/tryons`, Tailwind, react-icons.
Viết mới cho NCT Tailor: bước cắt ảnh (canvas), kéo-thả file, kiểm tra định dạng, giao diện.

### Văn bản giấy phép MIT

Permission is hereby granted, free of charge, to any person obtaining a copy of this software
and associated documentation files (the "Software"), to deal in the Software without restriction,
including without limitation the rights to use, copy, modify, merge, publish, distribute,
sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or
substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT
NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT
OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
