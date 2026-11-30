"""
Chuyển sản phẩm đang hiển thị trên website (trước đây viết cứng trong
pages/content.py → PRODUCTS) vào database, giữ nguyên tên, đường dẫn, màu,
ảnh và ảnh thử đồ ảo. Giá để trống (website hiện ghi "liên hệ tiệm").
Danh mục lấy theo menu Sản phẩm của website; chỉ "Suit" đã có sản phẩm.
"""

from django.db import migrations

CATEGORIES = [('suits', 'Suit', 'Vest công sở và suit may đo.', 1),
 ('weddings', 'Vest cưới', '', 2),
 ('shirts', 'Áo sơ mi', '', 3),
 ('vests', 'Áo gile', '', 4),
 ('trousers', 'Quần âu', '', 5),
 ('accessories', 'Phụ kiện', '', 6)]

PRODUCTS = [{'name': "Suit Plume tím đậm vân xương cá Super 160's",
  'slug': 'suit-do-ruou-xuong-ca',
  'tryon': {'before': 'images/tryon/suit-do-ruou-xuong-ca-truoc.webp',
            'after': 'images/tryon/suit-do-ruou-xuong-ca-sau.webp'},
  'colors': [{'name': 'Tím đậm',
              'hex': '#4a2c33',
              'group': 'Tím',
              'images': [('images/products/suit-do-ruou-xuong-ca-1.webp',
                          'Bộ suit tím đậm vân xương cá, hai khuy'),
                         ('images/products/suit-do-ruou-xuong-ca-2.webp',
                          'Cận ve áo và túi ngực của suit tím đậm')]}]},
 {'name': "Suit Plume nâu sọc mảnh Super 150's",
  'slug': 'suit-nau-hai-hang-khuy',
  'tryon': {'before': 'images/tryon/suit-nau-hai-hang-khuy-truoc.svg',
            'after': 'images/tryon/suit-nau-hai-hang-khuy-sau.svg'},
  'colors': [{'name': 'Nâu sọc',
              'hex': '#6b5848',
              'group': 'Nâu',
              'images': [('images/products/suit-nau-hai-hang-khuy-1.webp',
                          'Bộ suit nâu sọc mảnh hai hàng khuy, ve nhọn'),
                         ('images/products/suit-nau-hai-hang-khuy-2.webp',
                          'Cận ve nhọn và hàng khuy của suit nâu sọc')]}]},
 {'name': "Suit Brunico xanh midnight kẻ Glen Plaid Super 160's",
  'slug': 'suit-navy-ke-o-chim',
  'tryon': {'before': 'images/tryon/suit-navy-ke-o-chim-truoc.svg',
            'after': 'images/tryon/suit-navy-ke-o-chim-sau.svg'},
  'colors': [{'name': 'Xanh midnight',
              'hex': '#262a48',
              'group': 'Xanh dương',
              'images': [('images/products/suit-navy-ke-o-chim-1.webp',
                          'Bộ suit xanh midnight kẻ Glen Plaid, hai khuy'),
                         ('images/products/suit-navy-ke-o-chim-2.webp',
                          'Cận ve áo và túi ngực của suit xanh midnight')]}]},
 {'name': 'Suit Plume hai hàng khuy màu be, len Iride',
  'slug': 'suit-plume-be-hai-hang-khuy',
  'colors': [{'name': 'Be',
              'hex': '#807158',
              'group': 'Nâu',
              'images': [('images/products/suit-plume-be-hai-hang-khuy-1.webp',
                          'Bộ suit màu be hai hàng khuy, ve nhọn, khuy sáng màu'),
                         ('images/products/suit-plume-be-hai-hang-khuy-2.webp',
                          'Cận ve nhọn và hàng khuy của suit màu be')]}]},
 {'name': 'Iride dark brown wool and silk Plume suit',
  'slug': 'suit-plume-nau-dam-len-lua',
  'colors': [{'name': 'Nâu đậm',
              'hex': '#3c302d',
              'group': 'Nâu',
              'images': [('images/products/suit-plume-nau-dam-len-lua-1.webp',
                          'Bộ suit nâu đậm len pha lụa, hai khuy'),
                         ('images/products/suit-plume-nau-dam-len-lua-2.webp',
                          'Cận ve áo và túi ngực của suit nâu đậm')]}]},
 {'name': 'Suit Brunico xám vân sharkskin len Escorial',
  'slug': 'suit-brunico-xam-sharkskin',
  'colors': [{'name': 'Xám',
              'hex': '#5a595a',
              'group': 'Xám',
              'images': [('images/products/suit-brunico-xam-sharkskin-1.webp',
                          'Bộ suit xám vân sharkskin, hai khuy'),
                         ('images/products/suit-brunico-xam-sharkskin-2.webp',
                          'Cận ve áo và túi ngực của suit xám')]}]},
 {'name': "Suit Brunico xám than vân xương cá Super 150's wool",
  'slug': 'suit-brunico-xam-than-xuong-ca',
  'colors': [{'name': 'Xám than',
              'hex': '#26282c',
              'group': 'Đen',
              'images': [('images/products/suit-brunico-xam-than-xuong-ca-1.webp',
                          'Bộ suit xám than vân xương cá, hai khuy'),
                         ('images/products/suit-brunico-xam-than-xuong-ca-2.webp',
                          'Cận ve áo và túi ngực của suit xám than')]}]}]


def load(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    Product = apps.get_model("catalog", "Product")
    Color = apps.get_model("catalog", "ProductColor")
    Image = apps.get_model("catalog", "ProductImage")
    cats = {}
    for slug, name, description, order in CATEGORIES:
        cats[slug], _ = Category.objects.get_or_create(
            slug=slug, defaults={"name": name, "description": description, "sort_order": order},
        )
    for order, p in enumerate(PRODUCTS):
        if Product.objects.filter(slug=p["slug"]).exists():
            continue
        tryon = p.get("tryon") or {}
        product = Product.objects.create(
            category=cats["suits"], name=p["name"], slug=p["slug"], sort_order=order,
            tryon_before=tryon.get("before", ""), tryon_after=tryon.get("after", ""),
        )
        for c_order, c in enumerate(p["colors"]):
            color = Color.objects.create(product=product, name=c["name"], hex=c["hex"],
                                         group=c["group"], sort_order=c_order)
            for i_order, (path, alt) in enumerate(c["images"]):
                Image.objects.create(product=product, color=color, static_path=path,
                                     alt=alt, sort_order=i_order)


def unload(apps, schema_editor):
    Product = apps.get_model("catalog", "Product")
    Product.objects.filter(slug__in=[p["slug"] for p in PRODUCTS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(load, unload),
    ]
