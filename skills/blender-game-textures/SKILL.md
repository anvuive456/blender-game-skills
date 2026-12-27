---
name: blender-game-textures
description: Vẽ texture PBR (màu, normal, ORM) cho model game bằng numpy và bake bóng khe trong Blender, theo phong cách vẽ tay fantasy. Dùng skill này mỗi khi cần texture, chất liệu, bề mặt cho model 3D - giáp vảy, thép, đồng, da, vải, hoa văn, cờ có chữ - hoặc khi người dùng chê model "phẳng", "nhựa", "thiếu chi tiết", "đơn sắc", hay model lấm tấm khi nhìn xa; và khi cần nhiều biến thể màu từ một bộ texture. Procedural hand-painted PBR textures and baked AO for game assets.
---

# Texture cho model game

Cái làm model trông "vẽ tay" không phải là nhiễu, mà là ba thứ chồng lên nhau: **chi tiết nổi có thật trong normal map**, **màu đã vẽ sẵn tối ở khe và sáng ở gờ**, và **bóng khe toàn thân bake vào màu đỉnh**. Thiếu cái thứ ba thì mọi bộ phận trông như dán rời vào nhau.

## Môi trường

Python của Blender không có Pillow, scipy, nên vẽ texture bằng Python riêng:

```sh
python3 -m venv .venv-tex && .venv-tex/bin/pip install numpy pillow scipy
.venv-tex/bin/python scripts/paint_textures.py art/textures            # vẽ bộ mẫu
.venv-tex/bin/python scripts/paint_textures.py art/textures cloth gold # chỉ vẽ vài thứ
```

Chép `scripts/paint/` và `paint_textures.py` vào dự án rồi thêm chất liệu mới, mỗi chất liệu một file.

## Cách vẽ một chất liệu

Luôn đi từ bản đồ chiều cao. Màu, normal và độ nhám đều suy ra từ nó nên khớp nhau từng pixel:

```python
def paint_bark(folder):
    shape = (512, 512)
    height = 0.8 * noise(shape, (40, 5), 1) + 0.2 * noise(shape, 2, 2)      # thớ dọc: sigma (dọc, ngang)
    color = mix(srgb("#2c2118"), srgb("#6b533a"), 0.6 * height + 0.4 * grunge(shape, 3))
    color = shade_relief(color, height, dark=0.8, light=0.5, radius=8)      # khe tối, gờ sáng
    save_set(folder, "bark", color, height, rough=0.8 + 0.1 * height, metal=0.0, strength=6)
```

- `noise`, `grunge`, `normal_from_height` đều lặp được theo hai chiều. Khi vẽ hình (vảy, hoa văn), dùng toạ độ modulo để mép cũng khớp.
- Vẽ hình học bằng khoảng cách và `step(a, b, d)` để viền mượt, không răng cưa.
- `strength` của normal: vải 4, kim loại trơn 2, giáp vảy 9. Quá tay thì nhìn xa thành lấm tấm.
- Có sẵn 12 chất liệu: vảy giáp, vảy cá, vải, da thuộc, da người, tóc, lông vũ, gỗ/tre/đá/ngà (`natural`), sắt, thép, đồng, lưỡi kiếm.
- Xem `paint/paint_lamellar.py` (hình lặp, chồng lớp), `paint_cloth.py` (dệt, nhiều màu), `paint_gold.py` (kim loại cũ) làm mẫu.

## Màu sắc

- Mỗi chất liệu ba mức màu: sẫm, sáng, chỗ sờn. Nền giữ trầm, chỉ một hoặc hai chỗ rực (khăn, ngù, áo choàng) để nhận ra từ xa.
- Khe ngả nâu ấm hoặc xanh rêu, không dùng đen thuần.
- Đồng, vàng cũ: `metal` khoảng 0.5-0.6 chứ không phải 1. Kim loại thuần chỉ phản chiếu môi trường, mà game góc nhìn từ trên thường không có môi trường đẹp nên sẽ đen thui.
- Phát sáng chỉ cho vài vũ khí đặc biệt. Cái gì cũng phát sáng thì không còn gì đặc biệt.
- Hoa văn, chữ trên nền sáng cần viền sẫm mới đọc được.

## Biến thể màu, không nhân đôi dung lượng

`lamellar_red_color.png` và `lamellar_teal_color.png` dùng chung `lamellar_normal.png`, `lamellar_orm.png`: gọi `save_image` cho từng màu và `save_relief` một lần. `textured_material` (skill `blender-character-model`) tự bỏ phần sau dấu `_` cuối khi không thấy file riêng.

Texture lặp dùng chung cho mọi nhân vật tiết kiệm hơn nhiều so với bộ ảnh riêng từng nhân vật: 18 tướng dùng chung một thư mục khoảng 50 MB.

ORM theo glTF: R = AO (để 1), G = độ nhám, B = kim loại. Normal kiểu OpenGL (trục Y hướng lên). Trong Blender đặt normal và ORM là `Non-Color`.

## Bóng khe vào màu đỉnh

Gộp nhân vật thành một mesh rồi gọi `bake_shade(obj)` trong `scripts/bake_shade.py`. Nó bake AO bằng Cycles vào thuộc tính `Shade`, vật liệu nhân màu với thuộc tính này, glTF xuất ra `COLOR_0` và engine tự nhân.

- Bake **trước khi** gắn xương, ở tư thế đứng, và trước khi giảm lưới.
- Tầm AO ~0.16 m cho người. Xa quá thì cả thân xám xịt.
- Lưới quá thưa thì bóng loang lổ, vì bóng chỉ lưu ở đỉnh.
- Sắc da, môi, hốc mắt: ghi vào thuộc tính màu đỉnh `Tint` của từng bộ phận trước khi gộp. Ghi thẳng vào `Shade` thì bị bake xoá mất.
- Bộ xuất glTF có thể cảnh báo "More than one shader node tex image" cho vật liệu này; ảnh vẫn xuất đủ.

## Kiểm tra

1. Ghép 2 x 2 ô texture để soi đường nối.
2. Render model ở cự ly gần **và** ở cỡ thật trong game.
3. Lấm tấm khi nhìn xa mà nhìn gần vẫn đẹp là do thiếu mipmap: PNG không mang mipmap. Xem `blender-to-bevy`.
