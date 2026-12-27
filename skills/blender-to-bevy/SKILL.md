---
name: blender-to-bevy
description: Xuất model và animation từ Blender sang glTF rồi nạp, phát, kiểm tra trong game Bevy (viết và chạy thử với Bevy 0.20). Dùng skill này mỗi khi đưa model Blender vào Bevy, nối animation idle/chạy/đánh với gameplay, chuyển mềm giữa các animation, hoặc khi gặp lỗi model không hiện, quay ngược mặt, animation sai, nhân vật trượt chân, texture lấm tấm khi nhìn xa, hay cần chụp ảnh game mà không mở cửa sổ. Blender glTF export settings, AnimationGraph/AnimationTransitions wiring, mipmaps, headless screenshots for Bevy.
---

# Từ Blender vào Bevy

## Xuất

Dùng `scripts/export_game_gltf.py` (chạy trong Blender, `export_game_gltf(hero, "assets/models/x.gltf")`). Các lựa chọn quan trọng và lý do:

- `GLTF_SEPARATE` + `export_texture_dir="textures"`: nhiều model dùng chung một thư mục texture, thay vì mỗi `.glb` nhồi lại cùng một bộ ảnh.
- `export_vertex_color="MATERIAL"`: giữ bóng khe trong `COLOR_0`; Bevy tự nhân vào màu.
- `export_def_bones=True`: bỏ xương đích IK. `export_force_sampling=True`: bake IK và constraint.
- `export_animation_mode="ACTIONS"`: mỗi action thành một animation, xếp theo **thứ tự chữ cái** của tên, không phải thứ tự tạo. Thêm một action có thể làm lệch số thứ tự của các action khác.
- Giữ texture dạng PNG; Bevy chỉ đọc JPEG khi bật feature `jpeg`.

Kiểm tra file, đưa cả thứ tự animation mong đợi:

```sh
python3 scripts/check_gltf.py assets/models/*.gltf --clips Attack,Idle,Run
```

Nên có luôn một test trong game đọc `.gltf` (là JSON) và so tên, thứ tự, thời lượng animation với hằng số trong code. Lỗi lệch thứ tự không báo gì cả, nhân vật chỉ lặng lẽ diễn sai động tác.

## Nạp và phát animation

Đọc `references/bevy-animation.md` để lấy code đầy đủ. Khung chung:

1. Model là **con** của entity gameplay. Gameplay di chuyển và xoay entity cha.
2. Nạp `GltfAssetLabel::Scene(0)` và từng `Animation(i)`, dựng một `AnimationGraph::from_clips`.
3. Khi scene hiện ra (`WorldInstanceReady` ở 0.20, `SceneInstanceReady` ở bản cũ), tìm `AnimationPlayer` trong các con cháu, gắn `AnimationGraphHandle` và `AnimationTransitions` lên **chính entity đó**.
4. Một system chạy sau phần di chuyển, chọn animation theo trạng thái và chỉ gọi `transitions.play` khi trạng thái đổi. Gọi mỗi frame là animation đứng ở hình đầu.
5. Đã dùng `AnimationTransitions` thì phát mọi thứ qua nó, không gọi thẳng `player.play`.

Chuyển mềm: 0.16 giây giữa đứng và chạy, 0.08 giây khi vào đòn đánh (dài hơn là nuốt mất phần lấy đà).

**Tốc độ chạy**: phát với tốc độ `tốc độ di chuyển / tốc độ gốc của bước chạy` thì chân không trượt.

**Ra đòn**: lưu thời điểm bắt đầu, có hai mốc là lúc trúng đòn và lúc xong. Trước lúc trúng thì khoá di chuyển, sau đó cho người chơi huỷ phần thu thế để đi tiếp. Đây là thứ làm điều khiển có cảm giác nhạy.

**Hướng mặt**: -Y trong Blender thành +Z trong Bevy, còn `look_to` của Bevy hướng -Z về đích. Dùng `Quat::from_rotation_y(dir.x.atan2(dir.z))`, và xoay dần bằng `rotate_towards` (~12 rad/s).

## Mipmap

Bevy không tự tạo mipmap cho PNG, nên giáp nhiều chi tiết nhìn từ camera trên cao sẽ lấm tấm. Tạo chuỗi mip khi ảnh vừa nạp (`AssetEvent<Image>::Added`): thu nhỏ một nửa liên tiếp, **trung bình trong không gian tuyến tính** nếu ảnh là sRGB, đặt `mip_level_count`, sampler `Linear` và `anisotropy_clamp = 8`. Hoặc nén KTX2 lúc build.

## Nhìn tận mắt

Chụp cửa sổ game dễ ra ảnh đen (cửa sổ bị che) và làm phiền người dùng. Thay vào đó render vào ảnh, không mở cửa sổ:

```sh
mkdir -p examples && cp <skill>/scripts/model_shot.rs examples/
MODEL=models/heroes/a.gltf ANIM=4 OUT=/tmp/a.png cargo run --example model_shot
```

Ảnh có ba ô: trước, sau, và góc camera MOBA. Xong thì xoá example. Muốn chụp cả game thật thì làm tương tự: tắt `WinitPlugin`, dùng `ScheduleRunnerPlugin`, gắn `RenderTarget::Image` và `IsDefaultUiCamera` vào camera chính.

- Giả lập thao tác bằng cách nhấn `ButtonInput` trong `PreUpdate` (sau `InputSystems`) hoặc gửi message/event nội bộ. Đừng đặt vị trí con trỏ thật: nó giật chuột của người dùng.
- Người dùng đang mở `cargo run` thì khoá build bị giữ; đừng tắt tiến trình của họ. Chạy thẳng file trong `target/debug/examples/` khi đã build xong.
- API Bevy đổi mỗi bản. Khi tên không khớp, tìm trong mã nguồn bản đang dùng (`~/.cargo/registry/src/*/bevy_*`) thay vì đoán theo trí nhớ.

## Tra lỗi

| Triệu chứng | Kiểm tra |
| --- | --- |
| Không hiện gì | Đường dẫn tính từ `assets/`; feature `3d` (có glTF); chờ shader biên dịch vài giây |
| Đứng yên ở tư thế gốc | `AnimationGraphHandle` có nằm cùng entity với `AnimationPlayer` không |
| Diễn sai động tác | Thứ tự chữ cái của action; chạy `check_gltf.py` |
| Nhân vật tối đen | Kim loại quá cao mà không có ánh sáng môi trường |
| Quay lưng khi đi | Trục +Z, xem mục hướng mặt |
| Rung khi đổi trạng thái | `play` bị gọi lại mỗi frame, hoặc trạng thái nhấp nháy giữa hai hệ thống |
