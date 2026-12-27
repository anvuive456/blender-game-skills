# Dựng bề mặt

Ý tưởng trung tâm: mỗi bộ phận là một **hàm** `surface(u, v) -> điểm`. Có hàm rồi thì lớp giáp ngoài, viền, đinh tán, lớp lót đều bám đúng bề mặt mà không phải canh tay.

```python
from math import pi
import numpy as np
from kit.lifted import lifted
from kit.ring_point import ring_point
from kit.shell import shell
from kit.smooth_table import smooth_table
from kit.strip import strip

# z, nửa bề ngang, sâu trước, sâu sau, tâm y
TORSO = [(0.95, .165, .115, .110, 0), (1.10, .150, .105, .105, 0), (1.28, .195, .135, .125, 0), (1.42, .110, .070, .085, .01)]

def torso(theta, t):
    z = 0.95 + 0.47 * t
    wide, front, back, y = smooth_table(TORSO, z)
    return ring_point(theta, wide, front, back, y, z)

shell("Cuirass", torso, (-pi, pi, 65), (0, 1, 33), "lamellar", (6, -3), closed=True)
belt = [(a, 0.12) for a in np.linspace(-pi, pi, 65)[:-1]]
strip("Belt", lifted(torso, 0.006), belt, 0.05, 0.008, "leather", closed=True)
```

**Bẫy chiều mặt:** `lifted` và `strip` lấy hướng ra ngoài từ thứ tự (u, v). Giữ quy ước như trên, theta tăng về +X và t tăng lên trên, thì khoảng cách dương là ra ngoài. Cho t chạy từ trên xuống thì mọi lớp giáp, viền sẽ chìm vào thân mà không báo lỗi. `shell` đặt đầu khoảng v ở đỉnh ảnh, nên mặt có t đi lên cần tile v **âm** để hoa văn đúng chiều.

`theta = 0` là mặt trước. `ring_point` là siêu elip: `power` 2 là elip, 2.4 hơi vuông (thân người), 3 trở lên là hộp bo.

## Công thức theo bộ phận

- **Giáp nhiều lớp**: mỗi tầng một `shell` ngắn, tầng trên đè tầng dưới 1-2 cm, mỗi mép dưới một `strip` nổi. Chính các mép này bắt sáng và làm giáp trông nặng.
- **Váy, tà áo**: bán kính tăng dần theo chiều xuống, cộng `ripple` biên độ tăng dần về gấu. Lớp lót là `lifted(surface, -0.004)` với `inside=True`. Mép rách: rút ngắn t theo sóng răng cưa, chỉ trong 20% cuối.
- **Áo choàng**: cong ôm vai ở trên, xoè và lượn ở dưới, cách lưng ≥ 6 cm để còn chỗ cho chuyển động. Đủ hàng ngang (≥ 24) thì mới uốn được khi diễn hoạt.
- **Tay áo, ống quần**: `tube_surface` với bán kính theo (góc, t), thêm nếp dồn ở khuỷu và gối.
- **Bàn tay nắm**: dùng `parts/build_hand.py` (kèm `hand_frame.py`, `weapon_frame.py`), khớp sẵn với tư thế `down` và `hold` của bộ xương. Muốn tự dựng: `blob` với lòng tay 4 viên nang, mỗi ngón 3-4 viên nang gập quanh trục cán, ngón cái chặn ngoài. Hệ trục của tay (hướng cẳng tay, trục cán, hướng lòng tay) cũng là hệ của vũ khí, nên cán luôn nằm trong nắm tay.
- **Vũ khí**: `at = weapon_frame(side, pose)` cho hàm `at(x, y, z)` với x dọc cán, y ngang bản, z bề dày; gốc ở lòng bàn tay. Lưỡi có tiết diện sáu cạnh hoặc có rãnh, `sharp=25` để cạnh sắc bắt sáng.
- **Tóc**: một chỏm liền ôm sọ (`shell` lifted ~8 mm) để không hở da đầu, rồi phủ `strands` lên trên. Tóc dài đẩy ra sau cổ áo.
- **Giáp, đai trên người trần**: bắn tia từ trục thân ra (`BVHTree.ray_cast`) theo lưới góc x độ cao để lấy bán kính thật, làm trơn vài lượt, rồi dùng bảng đó làm hàm `surface`. Bỏ hai tay khỏi cây BVH trước, không thì tia trúng cánh tay.
- **Đá, búa**: một `blob` lớn duy nhất. Vài quả cầu chồng nhau trông ra vài quả cầu.

## Lưới

- `sharp` là góc tách cạnh cứng: 25 cho lưỡi thép, 40-50 cho giáp, 180 cho vải và da.
- Ngân sách cho góc nhìn MOBA: 30-60 nghìn tam giác sau khi giảm lưới 0.5. Bản nguồn cứ để dày.
- Chung một mật độ texel: `tile` đặt theo mét thật, đừng để thớ vải áo này to gấp đôi áo kia.
- Đặt tên object theo bộ phận có tiền tố rõ (`Skirt…`, `Cape…`, `Hair…`, `Blade…`): bước gắn xương và bước nắn tỉ lệ đều chọn bộ phận theo tên.
- Gộp thành một mesh **sau khi** gắn trọng số từng bộ phận, vì gộp rồi thì không còn biết đỉnh nào thuộc bộ phận nào.
- Mọi ngẫu nhiên dùng seed cố định, để dựng lại ra đúng model cũ.
