---
name: blender-character-model
description: Dựng model nhân vật, quái, vũ khí, đạo cụ 3D cho game bằng script Python chạy Blender ở chế độ nền (không cần chuột, không cần dịch vụ image-to-3D trả phí). Dùng skill này mỗi khi người dùng muốn tạo hoặc sửa model 3D bằng Blender - "làm model", "dựng nhân vật", "tạo tướng/hero/NPC/quái", "thêm giáp/mũ/vũ khí", "model xấu quá, low poly quá", "cổ dài, vai to" - kể cả khi họ chỉ đưa ảnh tham khảo và không nhắc tới Blender. Build stylized game characters, armor, weapons and props with headless Blender Python (bpy).
---

# Dựng model nhân vật bằng Blender Python

Bạn không nhìn thấy viewport, nên cách làm là: viết script dựng lại được từ đầu, render ra ảnh, **xem ảnh**, sửa, lặp lại. Chất lượng đến từ số vòng lặp này nhiều hơn là từ lần viết đầu tiên.

Skill đi cùng: `blender-game-textures` (bề mặt), `blender-character-animation` (xương, chuyển động), `blender-to-bevy` (đưa vào game). Nếu dự án đã có sẵn pipeline dựng model (tìm `import bpy` trong repo) thì mở rộng nó, đừng dựng cái thứ hai.

## Trước khi dựng

1. **Chốt phong cách.** Xin hoặc xem ảnh tham khảo. Phong cách sai là phải làm lại toàn bộ: khối nguyên thuỷ ghép lại (hộp, cầu, trụ) luôn trông low-poly dù có bao nhiêu chi tiết. Muốn ra chất fantasy kiểu HoN/Dota cần bề mặt cong liên tục, texture vẽ, và bóng khe bake sẵn.
2. **Làm một nhân vật mẫu cho người dùng duyệt** trước khi làm cả loạt. Phản hồi về tỉ lệ (cổ, vai, mũ) khi đó chỉ phải sửa một lần.
3. **Thống nhất quy ước**: đơn vị mét, bàn chân ở gốc toạ độ, mặt quay về **-Y** (glTF đổi thành +Z), bên trái nhân vật là +X, lưới người gốc cao ~1.7 m, phóng 1.05 là vừa cho anh hùng.

## Chạy Blender

```sh
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender   # Linux: blender
PYTHONDONTWRITEBYTECODE=1 $BLENDER -b --factory-startup --python-exit-code 1 -P build.py -- tham_số
```

- `--python-exit-code 1` là bắt buộc: thiếu nó thì script lỗi mà Blender vẫn thoát mã 0, bạn sẽ tưởng đã dựng xong.
- Chạy nền để không đụng cửa sổ Blender người dùng đang mở. Nếu phải dùng Blender đang mở (qua MCP), kiểm tra `bpy.data.filepath` và `bpy.data.is_dirty` trước khi ghi, và lưu sang tên file khác.
- Đầu script: `sys.path.insert(0, thư_mục_script)` rồi import. Mỗi nhân vật bắt đầu bằng `bpy.ops.wm.read_factory_settings(use_empty=True)`.
- Python của Blender có `numpy` nhưng không có Pillow, scipy.
- Dựng nhiều nhân vật: mỗi nhân vật một tiến trình Blender, chạy 4-5 cái song song.

## Bộ công cụ có sẵn

Chép `scripts/kit/` và `scripts/parts/` vào thư mục script của dự án (là package: `from kit.shell import shell`). Mọi hàm tạo object vào collection tên `"Hero"`, nên gọi `prepare_collection("Hero")` trước.

| Hàm | Dùng cho |
| --- | --- |
| `shell(name, surface, us, vs, material, tile)` | Lát một mặt tham số `surface(u, v)`: thân áo, giáp, váy, mũ, áo choàng |
| `lifted(surface, d)` | Mặt mới cách mặt gốc `d` mét: lớp giáp ngoài áo, lớp lót |
| `strip(name, surface, path, width, height)` | Viền nổi chạy trên mặt: nẹp vàng, đai, dây |
| `sweep`, `tube`, `tube_surface` | Thanh dẹt, ống theo đường cong: cán, dây, tay áo |
| `blob(name, capsules, voxel, smooth, material)` | Khối hữu cơ liền mạch từ các viên nang: bàn tay, búi tóc, đá |
| `strands`, `leaf` | Tóc, râu, ngù mũ, lông thú; lá, lông vũ |
| `blade_plate(name, at, outline, thickness)` | Lưỡi đao, giáo, rìu từ biên dạng |
| `load_human(library, ...)` | Lưới người CC0 đã đưa về gốc, phóng đầu, cắt phần không cần |
| `parts/build_hand`, `weapon_frame` | Bàn tay nắm và hệ trục vũ khí nằm gọn trong tay |
| `ring_point`, `ripple`, `curve`, `smooth_table` | Tiết diện siêu elip, nếp vải tất định, nội suy |

Vật liệu truyền bằng tên. Trước khi có texture, gán màu tạm để duyệt hình khối:

```python
hero = prepare_collection("Hero")
hero["palette"] = {"steel": [0.35, 0.37, 0.40], "cloth": "cloth_red"}  # màu tạm, hoặc tên bộ texture
hero["textures"] = "/đường/dẫn/textures"                              # có <tên>_color/_normal/_orm.png
```

Bảng `palette` là cách làm 18 nhân vật khác nhau từ cùng một bộ phận: bộ phận gọi `"lamellar"`, mỗi nhân vật đổi nó thành `lamellar_red`, `lamellar_teal`.

**Chưa rõ các bước ghép với nhau thế nào thì đọc `scripts/example_build.py` trước**: một nhân vật cầm giáo tối giản đi trọn từ lưới người, bộ phận, trọng số, gộp, bake, xương, animation tới glTF. Chép về làm khung.

Đọc `references/dung-be-mat.md` khi bắt đầu viết bộ phận: công thức cụ thể cho giáp, váy, áo choàng, tóc, bàn tay, vũ khí.
Đọc `references/nguoi-va-ti-le.md` khi dựng người: lấy lưới người CC0, số đo khớp, cách nắn mặt, sửa cổ và vai.

## Vòng lặp kiểm tra

Lưu `.blend` rồi chụp bảng ảnh:

```sh
$BLENDER -b hero.blend --python-exit-code 1 -P scripts/render_sheet.py -- /tmp/sheet.png
$BLENDER -b hero.blend --python-exit-code 1 -P scripts/render_sheet.py -- /tmp/head.png --target 0,-0.05,1.6 --span 0.5 --size 600
```

Mở ảnh ra xem thật, theo thứ tự này:

1. **Bóng dáng từ xa**: nhận ra nhân vật không? Trong MOBA họ chỉ cao vài chục pixel, nên mũ, vũ khí, áo choàng, màu chủ đạo quan trọng hơn chi tiết nhỏ.
2. **Tỉ lệ**: đầu, cổ, vai, mũ (xem bảng lỗi dưới).
3. **Xuyên và hở**: chụp cận nơi hai bộ phận gặp nhau, cả bốn phía. Lỗi hay nằm ở gáy, nách, cổ tay, chỗ lưỡi gắn cán.
4. **Chất liệu**: kim loại, vải, da có phân biệt được không.

## Lỗi đã gặp và cách chữa

| Triệu chứng | Nguyên nhân, cách chữa |
| --- | --- |
| "Cổ ngắn", "vai to" | Giáp vai và cổ áo nuốt mất cổ. Thu giáp vai trước, rồi mới nâng đầu 3-4 cm |
| "Vai cao", "gò cổ cao" ở người cởi trần | Nâng đầu đã kéo theo vai. Chỉ kéo phần cổ (\|x\| < 5 cm), hạ mỏm vai ~2 cm và gò cơ thang ~2.5 cm |
| "Nón to" | Chỏm mũ chỉ được rộng hơn sọ ~1 cm mỗi bên; chùm lông tối đa bằng chiều cao đầu |
| Hở da đầu, mũ lệch | Mũ và tóc dựng cho một cỡ đầu. Phóng đầu thì phóng mũ, tóc cùng tâm, cùng hệ số |
| Ống bị xoắn ở khuỷu | Dùng `frames()` (hệ trục trượt song song), không tính pháp tuyến độc lập từng điểm |
| Thấy lớp lót từ ngoài | Lót đặt `inside=True` và lùi vào trong bằng `lifted(surface, -0.004)` |
| Đầu vũ khí trông rời cán | Cho cán đâm xuyên vào đầu vũ khí, thêm vòng đai che mối nối |
| Lông thú như rơm, tua như cây dù | Quá ít lọn. Tăng số lọn, giảm bán kính, cho độ dài và hướng ngẫu nhiên có seed |
| Mặt nữ trông nam tính | Hàm và lông mày. Thu hàm, lông mày mảnh, mắt sáng hơn, môi đậm màu hơn |
| Chữ, hoa văn bị méo | UV theo mép rách. Chỉ cho mép rách ở 20% cuối, giữ phần có hoa văn phẳng |

## Khi người dùng góp ý

Góp ý về tỉ lệ thường nói triệu chứng ("cổ dài") chứ không phải nguyên nhân (đầu nâng quá, vai xuôi quá, hoặc cổ áo thấp). Chụp cận trước/sau cùng góc, sửa từng bước 1-2 cm, và áp sửa đổi vào **bộ phận dùng chung** để mọi nhân vật cùng được sửa. Sau đó dựng lại tất cả và xem lại cả những nhân vật không bị nhắc tới.

Nói thật khi chưa đạt ảnh tham khảo: điêu khắc tay của nghệ sĩ vẫn hơn script ở khuôn mặt và cơ bắp. Nêu rõ điểm nào còn thua để người dùng tự quyết.
