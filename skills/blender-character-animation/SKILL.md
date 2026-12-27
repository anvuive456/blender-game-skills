---
name: blender-character-animation
description: Gắn xương (rig, skin weight) và làm animation cho nhân vật game bằng Blender Python - đứng chờ, chạy, đánh thường, tung chiêu, xoay, lao tới - gồm cả áo choàng, váy, tóc, vũ khí cán dài. Dùng skill này mỗi khi người dùng muốn nhân vật "cử động", "có animation", "idle", "chạy", "đánh", "dùng skill", "rig", "gắn xương", hoặc than chân trượt, đùi xuyên váy, tay gãy, vũ khí xuyên người. Rig and animate humanoid game characters procedurally in headless Blender; no mocap or keyframing by hand.
---

# Rig và animation bằng script

Không nhìn thấy chuyển động nên phải chụp nhiều thời điểm thành bảng ảnh rồi đọc từng ô. Viết tư thế bằng hàm của pha 0..1 (chuyển động lặp) hoặc bằng vài mốc tư thế (động tác một lần), ghi thành keyframe từng hình.

## Bộ công cụ

Chép `scripts/kit/` và `scripts/rig/` vào thư mục script của dự án (chung chỗ với `kit/` của skill `blender-character-model` nếu có).

| File | Nội dung |
| --- | --- |
| `rig/build_rig.py` | Bộ xương người ~1.7 m có áo choàng, váy, tóc, dải lưng, cờ, và IK chân, tay cầm cán. Cần collection `"Hero"` |
| `rig/arm_joints.py`, `*_weights.py` | Vị trí khớp và trọng số theo vị trí cho từng loại bộ phận |
| `rig/body_weights.py`, `rig/bend_arm.py` | Trọng số cho cả thân người trần; nắn tay sang thế cầm cán |
| `rig/weight_part.py` | Ghi trọng số thành vertex group, tối đa 4 xương mỗi đỉnh |
| `rig/idle_pose.py`, `run_pose.py`, `foot_path.py`, `leg_angles.py` | Đứng chờ và chạy |
| `rig/motion_pose.py`, `rig/motions/*.py` | Động tác một lần: chém, bổ, đâm, phóng chiêu, hiệu triệu, xoay |
| `rig/record_action.py` | Ghi một hàm tư thế thành action |
| `render_sheet.py` | Chụp bảng ảnh các thời điểm |

Số đo trong bộ này là của người ~1.7 m (bảng khớp trong `blender-character-model/references/nguoi-va-ti-le.md`). Nhân vật khác cỡ: dùng tham số `scale`. Khác hẳn dáng người: sửa toạ độ trong `build_rig.py`, `arm_joints.py`, `leg_angles.py`.

Gọi bộ xương: `build_rig(tên, arms, lift, scale)`. `arms` là `{-1: ("hold", True), 1: ("down", False)}`: -1 là tay phải, `"hold"` có đích IK để giữ cán dài, `"down"` buông và xoay từng khớp, giá trị thứ hai là có cầm vũ khí. `lift` là độ nâng đầu so với lưới gốc (mét), `scale` là cỡ cả người.

Mọi số hình trong bộ này tính theo **30 hình/giây**; đặt `scene.render.fps = 30` trước khi xuất, vì Blender mặc định 24 và mọi động tác sẽ chậm đi.

Ví dụ trọn vẹn từ lưới tới glTF: `blender-character-model/scripts/example_build.py`.

## Trục và dấu

Tư thế là `{xương: (xoay x, y, z theo độ, dời x, y, z theo mét)}`, theo **trục của nhân vật** chứ không phải trục riêng của xương: X sang trái nhân vật, -Y về trước, Z lên. `record_action` tự đổi sang trục xương, nhờ vậy cùng một dấu có cùng nghĩa ở mọi xương:

- Thân, đầu: xoay X dương là chúi về trước. Z dương là quay sang trái.
- Tay buông, chân: xoay X **âm** là đưa ra trước (-90 là ngang trước mặt, -160 là quá đầu). Khuỷu gập cũng là X âm.
- Xoay là tương đối so với xương cha; các xương IK target thì tương đối so với gốc.

## Gắn trọng số

1. Gắn **từng bộ phận trước khi gộp mesh**, chọn quy tắc theo tên object: vũ khí 100% vào `Hand`, mũ và tóc ngắn 100% vào `Head`, giáp vai 65% `Shoulder` + 35% `UpperArm`, giáp và áo dùng `torso_weights`, váy `skirt_weights`, áo choàng `cape_weights`. Tự động (heat map) của Blender làm giáp cứng bị dẻo và dính áo choàng vào chân.
2. Bộ phận không khớp quy tắc nào thì `raise`, đừng im lặng gán bừa.
3. Lưới phải ở đúng tư thế của xương lúc gắn. Tay `"hold"` mà lưới còn buông thì gọi `bend_arm` trước.
4. Cằm và hàm phải theo xương `Head`, không theo `Neck`, nếu không quay đầu là mặt méo.
5. Vật cứng không được chia trọng số giữa hai xương xoay khác nhau nhiều, nó sẽ cong.

## Chuyển động lặp

- Chỉ dùng sóng có số nguyên chu kỳ (`sin(2π(n·pha - trễ))`), để hình cuối trùng hình đầu.
- **Đứng chờ** 5-6 giây: thở hai nhịp, đổi trọng tâm một nhịp, đầu trễ hơn ngực, tóc và áo trễ hơn nữa. Biên độ nhỏ: ngực 1-2 độ. Bàn chân và cán chống đất do IK giữ yên.
- **Chạy** ~0.6 giây: đi từ quỹ đạo bàn chân (`foot_path`), không đi từ góc xoay. Trong pha chạm đất, bàn chân phải lùi **thẳng đều** thì mới không trượt. Từ đó tính tốc độ gốc: quãng lùi / (tỉ lệ chạm đất x chu kỳ), và ghi lại con số này để engine chỉnh tốc độ phát.
- Vai ngược hông, tay ngược chân, thân thấp nhất giữa lúc chân trụ, người chúi 7-10 độ.
- Tay cầm vũ khí vung nửa biên độ. Tay giữ cán dài nhấc cán khỏi đất và chúi mũi về trước.
- Áo thụng: rút sải chân còn 0.6.

## Động tác một lần

Mỗi động tác là một file trong `rig/motions/`, trả về `(số hình, mốc)`. Công thức chung, theo tỉ lệ thời gian:

    0        đứng (tư thế rỗng {})
    ~0.25    lấy đà: đi NGƯỢC hướng đòn, vặn thân, dồn chân sau
    ~0.43    ra đòn: thân xoay trước, tay theo sau, bước chân, hạ trọng tâm
    ~0.60    giữ hoặc đi quá đà một chút, để mắt kịp thấy
    1        về đứng

- Khoảng từ lấy đà tới ra đòn càng ngắn thì đòn càng mạnh. Tổng 0.7-1.0 giây.
- Lực đọc ra từ **hông và thân**, không phải từ tay. Thân không xoay thì đòn nào cũng như xua ruồi.
- Bù cổ: ngực xoay +20 thì đầu xoay -20 đến -30, để mắt vẫn nhìn mục tiêu.
- `ease_table` nội suy không vọt quá mốc, dùng nó thay cho Hermite thường: vọt quá là chân lún đất và tay rung ở đoạn giữ.
- Bắt đầu và kết thúc đúng ở tư thế đứng thì nối đòn liên tiếp mới không giật.
- Viết sẵn hai bản tay cho mỗi động tác: `Arm` (tay buông, xoay khớp) và `Pole` (tay giữ cán, dời đích IK). Một bộ động tác nhờ vậy dùng được cho cả đội hình.
- Cán dài: nghiêng về trước thì chuôi quét ra sau. Kiểm tra chuôi có xuyên thân không khi xoay Z âm.

## Váy và áo choàng

- Đùi xuyên váy là lỗi gặp đầu tiên khi chạy. Tính góc đùi và cẳng thật từ IK (`leg_angles`), cho vạt trước mở **ít nhất** bằng góc đùi, gấu rủ theo cẳng chân; vạt trái và phải tách riêng.
- Vạt là con của hông, nên trừ đi độ chúi của hông.
- Vạt khố hẹp ở giữa: đừng dùng `skirt_weights` (nó chia đôi trái/phải nên vạt bị kéo xéo). Hướng nên thử là gắn cả vạt vào một xương riêng ở giữa (chưa kiểm chứng), mở theo đùi đang đưa cao hơn.
- Áo choàng ba đốt, đốt dưới trễ hơn đốt trên (`wind(0.05 * k)`).

## Kiểm tra

```sh
blender -b hero.blend --python-exit-code 1 -P scripts/render_sheet.py -- /tmp/a.png --actions Run,Attack --times 6
```

Thử nhanh mà không dựng lại model: mở `.blend` đã có, import lại module tư thế, gọi `record_action` rồi chụp (vài giây thay vì cả phút).

Xem ở từng ô: chân có chạm đất, có lún không; đùi có thò ra váy không; khuỷu và gối gập đúng chiều không; vũ khí có xuyên thân, xuyên đất không; mặt có nhìn về trước không. Kiểm tra mỗi **kiểu** nhân vật một đại diện: giáp, cởi trần, áo thụng, hai vũ khí, cán dài, tay trái cầm vật. Chỉ xem nhân vật đầu tiên là bỏ sót lỗi.

Xuất sang game: xem `blender-to-bevy`. IK và xương đích không cần bake tay, bộ xuất glTF lấy mẫu từng hình.
