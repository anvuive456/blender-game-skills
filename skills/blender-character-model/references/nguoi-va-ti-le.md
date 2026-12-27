# Người và tỉ lệ

## Lưới người có sẵn

Đừng tự nặn mặt và bàn chân từ đầu. Dùng Human Base Meshes của Blender Studio (giấy phép CC0, dùng được cho game thương mại):

    https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip

Giải nén vào một thư mục riêng, lấy `human_base_meshes_bundle.blend`. Trên macOS, Python hệ thống có thể cần `SSL_CERT_FILE=/etc/ssl/cert.pem`; `curl` thì không.

Dùng `load_human(library, female, head, keep)` trong `kit/`. Nó đã xử lý sẵn những chỗ dễ sai: các lưới trong file xếp cạnh nhau (thân nam lệch x = -2.26 m), mắt là con của thân, có modifier Multires, mắt nữ thấp hơn nam 4 cm.

Lưu ý:
- Lưới gốc cao 1.68 m (nam), 1.64 m (nữ). Muốn cao hơn thì phóng cả nhân vật ở cuối, đừng sửa từng khớp.
- Bàn tay gốc xoè ra. Bỏ bằng `keep` rồi thay bằng `parts/build_hand.py`.
- Hai tay gốc buông xuôi. Nhân vật cầm cán dài: nắn tay bằng `rig/bend_arm.py` (skill animation) trước khi gắn xương.
- Lưới nam có đủ bộ phận sinh dục. Nhân vật đóng khố, váy ngắn: xoá vùng háng trong `keep` và che bằng một khối vải kín, vì lúc chạy váy sẽ mở ra.
- Nhân vật mặc giáp kín: chỉ giữ đầu và cổ (`z >= 1.40`, `|x| <= 0.115`). Cởi trần: giữ cả thân.
- Mọi thao tác nắn nên dùng độ rơi Gauss: `v += move * exp(-d² / (2 r²))`.

## Số đo khớp (lưới gốc ~1.7 m, đứng, chân hơi dang)

| Khớp | x (bên trái) | y | z |
| --- | --- | --- | --- |
| Hông (gốc đùi) | 0.105 | 0.010 | 0.92 |
| Gối | 0.133 | 0.012 | 0.49 |
| Cổ chân | 0.173 | 0.053 | 0.10 |
| Vai | 0.185 | 0.008 | 1.375 |
| Khuỷu (buông) | 0.272 | -0.006 | 1.13 |
| Cổ tay (buông) | 0.366 | -0.066 | 0.872 |
| Khuỷu (giữ cán) | 0.276 | 0.016 | 1.135 |
| Cổ tay (giữ cán) | 0.318 | -0.225 | 1.112 |
| Đáy cổ / đáy sọ / đỉnh đầu | 0 | 0 | 1.42 / 1.51 / 1.69 |

Tâm và bán kính cẳng chân thật (cx, cy, rx, ry) để quấn xà cạp, ống giày: z=.10: .173 .053 .032 .043 · z=.20: .166 .060 .039 .041 · z=.30: .158 .055 .053 .055 · z=.40: .150 .040 .047 .056 · z=.48: .130 .017 .054 .049. Với da trần, tốt nhất là bắn tia (`obj.ray_cast`) để tìm bề mặt thật rồi mới đặt dây, đai lên.

## Tỉ lệ cách điệu

- Phóng đầu 1.05 (nữ) đến 1.08 (nam) quanh điểm (0, -0.02, 1.45), hoà dần từ z = 1.38 đến 1.46. Hơn 1.12 là ra trẻ con.
- Giáp kín: nâng đầu ~3.8 cm để lộ cổ trên cổ áo. Cởi trần: không nâng, thậm chí hạ ~3 cm, vì không có cổ áo che.
- Vóc nữ hoặc thiếu niên: nhân bề ngang 0.90, bề sâu 0.92 cho phần thân. Đô con: 1.08.
- Phóng cả nhân vật (1.04-1.1) sau cùng, cho cả lưới lẫn xương.

## Khuôn mặt

Phân biệt người với người chủ yếu bằng: bề ngang hàm, độ dài cằm, bề ngang mũi (mỗi thứ chỉ ±5 mm), lông mày, râu, sắc da. Các điểm nắn dùng được cho lưới nam: góc hàm (0.052, -0.095, 1.490) bán kính 22 mm; cằm (0, -0.140, 1.472) 18 mm; cánh mũi (0.014, -0.155, 1.540) 9 mm; gò má (0.050, -0.128, 1.548) 17 mm.

Tô da, môi, mắt bằng màu đỉnh theo khoảng cách tới các điểm mốc: đỡ một bộ texture riêng cho từng khuôn mặt. Ghi vào thuộc tính màu `"Tint"` của từng bộ phận trước khi gộp; `bake_shade` sẽ nhân nó vào bóng khe.
