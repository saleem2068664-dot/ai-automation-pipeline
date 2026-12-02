import os
import cv2
import numpy as np
import math
import subprocess
import asyncio
import edge_tts

# -------------------------------------------------------------
# 1. ANCIENT EGYPT HISTORY SCRIPT (DNA-1 NOIR STICKMAN STYLE)
# -------------------------------------------------------------
C_VOID       = (0, 0, 0)         # #000000 Pitch Black Void
C_BODY_NEAR  = (231, 228, 228)   # #E4E4E7 Matte Near-Limb
C_BODY_FAR   = (122, 113, 113)   # #71717A Depth Far-Limb
C_OUTLINE    = (91, 82, 82)      # #52525B Silhouette Rim
C_FLOOR      = (42, 39, 39)      # #27272A Floor Horizon
C_WHITE      = (255, 255, 255)   # #FFFFFF Glowing Eyes / Core
C_GOLD       = (11, 158, 245)    # #F59E0B Pharaoh Gold Accent
C_CRIMSON    = (68, 68, 239)     # #EF4444 Torch Crimson Glow
C_CYAN       = (212, 182, 6)     # #06B6D4 Nile Water / Sweat Drops
C_EMERALD    = (129, 185, 16)    # #10B981 Ancient Mystery Accent

VOICE_NAME = "ur-PK-AsadNeural"

HISTORY_SCENES = [
    {
        "id": "scene1_2500bc",
        "title": "ANCIENT EGYPT: 2500 BC",
        "voice": "آج سے ساڑھے چار ہزار سال پہلے، قدیم مصر کے صحرا میں انسانوں نے دنیا کا سب سے بڑا عجوبہ تعمیر کیا۔"
    },
    {
        "id": "scene2_heavy_stone",
        "title": "THE IMPOSSIBLE WEIGHT",
        "voice": "بغیر کسی جدید کرین یا مشین کے، ہزاروں مزدوروں نے دو دو ٹن وزنی پتھروں کو اپنے ہاتھوں سے کھینچا۔"
    },
    {
        "id": "scene3_sand_secret",
        "title": "THE HIDDEN ENGINEERING",
        "voice": "لیکن تاریخ کا اصل راز یہ تھا کہ وہ ریت پر پانی ڈال کر رگڑ کم کرتے اور بھاری پتھروں کو تیزی سے سرکا دیتے!"
    },
    {
        "id": "scene4_secret_chamber",
        "title": "INSIDE THE PHARAOH TOMB",
        "voice": "ان اہرام کے اندر ایسے خفیہ تہہ خانے اور جال بچھائے گئے تھے جو صدیوں تک دنیا کی نظروں سے اوجھل رہے۔"
    },
    {
        "id": "scene5_eternal_legacy",
        "title": "4,500 YEARS LATER",
        "voice": "وقت کے طوفان گزر گئے، سلطنتیں مٹ گئیں، مگر قدیم انسان کی یہ لازوال نشانی آج بھی کھڑی ہے۔"
    }
]

# -------------------------------------------------------------
# 2. AUDIO & ANCIENT HISTORY SOUND DESIGN
# -------------------------------------------------------------
async def record_voice(text: str, out_path: str):
    comm = edge_tts.Communicate(text, VOICE_NAME, rate="-3%", pitch="-2Hz")
    await comm.save(out_path)

def get_duration(file_path: str) -> float:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", file_path
    ]
    try:
        return float(subprocess.check_output(cmd).strip())
    except Exception:
        return 6.0

def build_history_soundtrack(total_dur: float, scene_starts: list, dest_path: str):
    """Deep desert drone + rhythmic stone-hauling drum + transition whooshes + mystery chime"""
    sr = 44100
    t = np.linspace(0, total_dur, int(sr * total_dur), endpoint=False)

    # Atmospheric desert mystery drone (D minor harmonic)
    drone = (
        0.22 * np.sin(2 * np.pi * 58.27 * t) +
        0.15 * np.sin(2 * np.pi * 87.31 * t) +
        0.10 * np.sin(2 * np.pi * 116.54 * t)
    ) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.09 * t))

    audio = drone.copy()

    # Slow rhythmic ancient hand drum beats
    for bt in np.arange(0.3, total_dur, 1.35):
        d_len = int(sr * 0.35)
        d_t = np.linspace(0, 0.35, d_len, endpoint=False)
        drum = 0.28 * np.sin(2 * np.pi * (95 - 40 * d_t) * d_t) * np.exp(-d_t * 11.0)
        idx = int(bt * sr)
        if idx + d_len < len(audio):
            audio[idx:idx + d_len] += drum

    # Cinematic Whoosh at every scene cut
    w_dur = 0.40
    w_len = int(sr * w_dur)
    w_t = np.linspace(0, w_dur, w_len, endpoint=False)
    bell = np.sin(np.pi * (w_t / w_dur)) ** 2
    np.random.seed(12)
    whoosh = (np.random.uniform(-0.3, 0.3, w_len) * 0.6 + np.sin(2 * np.pi * (250 - 150 * (w_t / w_dur)) * w_t) * 0.4) * bell * 0.45

    for st in scene_starts[1:]:
        idx = int(max(0, st - 0.1) * sr)
        if idx + w_len < len(audio):
            audio[idx:idx + w_len] += whoosh

    # Ancient mystery chime in Scene 4 & 5
    for ct in [scene_starts[3] + 0.3, scene_starts[4] + 0.3]:
        c_len = int(sr * 1.5)
        c_t = np.linspace(0, 1.5, c_len, endpoint=False)
        chime = (0.28 * np.sin(2 * np.pi * 587.33 * c_t) + 0.14 * np.sin(2 * np.pi * 880.0 * c_t)) * np.exp(-c_t * 2.5)
        idx = int(ct * sr)
        if idx + c_len < len(audio):
            audio[idx:idx + c_len] += chime

    audio = audio / (np.max(np.abs(audio)) + 1e-6) * 0.28
    pcm = (audio * 32767).astype(np.int16)
    raw = dest_path + ".raw"
    pcm.tofile(raw)
    subprocess.run([
        "ffmpeg", "-y", "-f", "s16le", "-ar", "44100", "-ac", "1",
        "-i", raw, dest_path
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# -------------------------------------------------------------
# 3. NOIR STAGE, PYRAMID & STICKMAN RIG HELPERS
# -------------------------------------------------------------
def draw_spotlight_stage(frame, spot_x, floor_y, beam_color=C_GOLD, beam_opacity=0.11, pool_rx=100):
    h, w = frame.shape[:2]
    overlay = frame.copy()
    beam_pts = np.array([
        [int(spot_x - 36), 0],
        [int(spot_x + 36), 0],
        [int(spot_x + pool_rx * 1.45), floor_y],
        [int(spot_x - pool_rx * 1.45), floor_y]
    ], dtype=np.int32)
    cv2.fillPoly(overlay, [beam_pts], beam_color)
    cv2.addWeighted(overlay, beam_opacity, frame, 1.0 - beam_opacity, 0, frame)

    pool_overlay = frame.copy()
    cv2.ellipse(pool_overlay, (int(spot_x), floor_y), (pool_rx, 16), 0, 0, 360, beam_color, -1)
    cv2.addWeighted(pool_overlay, 0.22, frame, 0.78, 0, frame)
    cv2.line(frame, (0, floor_y), (w, floor_y), C_FLOOR, 2)

def draw_noir_pyramid(frame, apex_x, floor_y, half_w, height, glow_color=C_GOLD, highlight=True):
    pts = np.array([
        [int(apex_x), int(floor_y - height)],
        [int(apex_x - half_w), floor_y],
        [int(apex_x + half_w), floor_y]
    ], dtype=np.int32)
    # Dark body with subtle stone facet
    left_face = np.array([
        [int(apex_x), int(floor_y - height)],
        [int(apex_x - half_w), floor_y],
        [int(apex_x - int(half_w * 0.15)), floor_y]
    ], dtype=np.int32)
    cv2.fillPoly(frame, [pts], (18, 16, 16))
    cv2.fillPoly(frame, [left_face], (28, 25, 22))
    if highlight:
        cv2.polylines(frame, [pts], True, glow_color, 2, cv2.LINE_AA)
        # Golden capstone (Pyramidion)
        cap = np.array([
            [int(apex_x), int(floor_y - height)],
            [int(apex_x - int(half_w * 0.16)), int(floor_y - height + int(height * 0.16))],
            [int(apex_x + int(half_w * 0.16)), int(floor_y - height + int(height * 0.16))]
        ], dtype=np.int32)
        cv2.fillPoly(frame, [cap], glow_color)

def draw_stickman(frame, x, y, scale=1.0, walk_phase=0.0, crouch=0.0, bow_deg=0.0,
                  arm_forward=0.0, arm_raise=0.0, silhouette=False, eye_scale=1.0, alpha=1.0, facing=1):
    target = frame if alpha >= 0.99 else frame.copy()
    th = max(4, int(6 * scale))
    near_col = C_VOID if silhouette else C_BODY_NEAR
    far_col  = C_VOID if silhouette else C_BODY_FAR

    crouch_px = int(26 * scale * crouch)
    bow_rad = math.radians(bow_deg * facing)

    hip = (int(x), int(y - 70 * scale + crouch_px))
    torso_len = 64 * scale
    neck = (
        int(hip[0] + math.sin(bow_rad) * torso_len),
        int(hip[1] - math.cos(bow_rad) * torso_len)
    )
    head_r = int(22 * scale)
    head_c = (
        int(neck[0] + math.sin(bow_rad) * (head_r + 4)),
        int(neck[1] - math.cos(bow_rad) * (head_r + 4))
    )

    stride = math.sin(walk_phase) * 32 * scale
    lift1 = max(0.0, math.cos(walk_phase)) * 13 * scale
    lift2 = max(0.0, -math.cos(walk_phase)) * 13 * scale

    foot_far  = (int(x - stride), int(y - lift2))
    foot_near = (int(x + stride), int(y - lift1))
    knee_far  = (int((hip[0] + foot_far[0]) / 2 + 8 * crouch * facing), int((hip[1] + foot_far[1]) / 2 - 6 * crouch))
    knee_near = (int((hip[0] + foot_near[0]) / 2 + 12 * crouch * facing), int((hip[1] + foot_near[1]) / 2 - 6 * crouch))

    sh = (int(neck[0]), int(neck[1] + 10 * scale))
    hand_far = (
        int(sh[0] + (math.sin(walk_phase) * 24 * scale) + facing * arm_forward * 45 * scale),
        int(sh[1] + 42 * scale - arm_raise * 75 * scale)
    )
    hand_near = (
        int(sh[0] - (math.sin(walk_phase) * 24 * scale) + facing * arm_forward * 52 * scale),
        int(sh[1] + 42 * scale - arm_raise * 85 * scale)
    )

    if silhouette:
        for p1, p2 in [(hip, knee_far), (knee_far, foot_far), (hip, neck), (sh, hand_far),
                       (hip, knee_near), (knee_near, foot_near), (sh, hand_near)]:
            cv2.line(target, p1, p2, C_OUTLINE, th + 3, cv2.LINE_AA)
        cv2.circle(target, head_c, head_r + 2, C_OUTLINE, -1, cv2.LINE_AA)

    cv2.line(target, hip, knee_far, far_col, th, cv2.LINE_AA)
    cv2.line(target, knee_far, foot_far, far_col, th, cv2.LINE_AA)
    cv2.line(target, sh, hand_far, far_col, th - 1, cv2.LINE_AA)

    cv2.line(target, hip, neck, near_col, th + 1, cv2.LINE_AA)
    cv2.circle(target, head_c, head_r, near_col, -1, cv2.LINE_AA)

    cv2.line(target, hip, knee_near, near_col, th, cv2.LINE_AA)
    cv2.line(target, knee_near, foot_near, near_col, th, cv2.LINE_AA)
    cv2.line(target, sh, hand_near, near_col, th - 1, cv2.LINE_AA)

    eye_col = C_VOID if not silhouette else C_WHITE
    eye_h = max(2, int(6 * scale * eye_scale))
    eye_w = max(2, int(4 * scale))
    cv2.ellipse(target, (head_c[0] + int(facing * 5 * scale), head_c[1] - int(3 * scale)), (eye_w, eye_h), 0, 0, 360, eye_col, -1)
    cv2.ellipse(target, (head_c[0] + int(facing * 14 * scale), head_c[1] - int(3 * scale)), (eye_w, eye_h), 0, 0, 360, eye_col, -1)

    if alpha < 0.99:
        cv2.addWeighted(target, alpha, frame, 1.0 - alpha, 0, frame)
    return hand_near

def draw_floor_reflection(frame, x, floor_y):
    refl = frame.copy()
    cv2.ellipse(refl, (int(x), floor_y + 24), (16, 20), 0, 0, 360, C_BODY_FAR, -1)
    cv2.addWeighted(refl, 0.14, frame, 0.86, 0, frame)

def draw_upper_title(frame, title, y_pos=135):
    font = cv2.FONT_HERSHEY_DUPLEX
    size = cv2.getTextSize(title, font, 1.38, 3)[0]
    tx = (frame.shape[1] - size[0]) // 2
    cv2.putText(frame, title, (tx + 3, y_pos + 3), font, 1.38, (18, 18, 18), 4, cv2.LINE_AA)
    cv2.putText(frame, title, (tx, y_pos), font, 1.38, C_WHITE, 3, cv2.LINE_AA)

# -------------------------------------------------------------
# 4. 30 FPS FRAME-BY-FRAME HISTORY SCENES
# -------------------------------------------------------------
def render_history_scene(scene_id: str, title: str, duration: float, out_path: str):
    w, h, fps = 1280, 720, 30
    floor_y = int(h * 0.74)
    total_frames = max(1, int(duration * fps))

    vw = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    np.random.seed(99)
    stars = [(np.random.randint(40, w - 40), np.random.randint(30, floor_y - 220), np.random.uniform(0, 6.28)) for _ in range(45)]
    water_drops = [{"x": np.random.randint(360, 820), "y": np.random.randint(250, floor_y), "sp": np.random.uniform(6, 10)} for _ in range(28)]

    for f in range(total_frames):
        t = f / fps
        p = f / max(1, total_frames - 1)
        frame = np.zeros((h, w, 3), dtype=np.uint8)

        # --- SCENE 1: 2500 BC DESERT NIGHT & GREAT PYRAMID ---
        if scene_id == "scene1_2500bc":
            for sx, sy, ph in stars:
                br = int(140 + 115 * math.sin(t * 2.5 + ph))
                cv2.circle(frame, (sx, sy), 2, (br, br, br), -1)

            draw_noir_pyramid(frame, int(w * 0.68), floor_y, 210, 260, C_GOLD, True)
            draw_noir_pyramid(frame, int(w * 0.43), floor_y, 130, 165, (30, 90, 140), True)

            hero_x = int(w * 0.24)
            draw_spotlight_stage(frame, hero_x, floor_y, C_GOLD, 0.11)
            draw_floor_reflection(frame, hero_x, floor_y)
            blink = 0.15 if (f % 80) < 4 else 1.0
            draw_stickman(frame, hero_x, floor_y, scale=1.1, bow_deg=-6 * math.sin(t * 1.2), eye_scale=blink)
            draw_upper_title(frame, title)

        # --- SCENE 2: PULLING THE 2-TON STONE BLOCK ---
        elif scene_id == "scene2_heavy_stone":
            stone_x = int(w * 0.62 - p * 90)
            hero_x  = int(stone_x - 210)
            draw_spotlight_stage(frame, int((stone_x + hero_x) / 2), floor_y, C_WHITE, 0.09, pool_rx=160)
            draw_floor_reflection(frame, hero_x, floor_y)

            # Giant 2-Ton Limestone Block
            cv2.rectangle(frame, (stone_x, floor_y - 125), (stone_x + 150, floor_y), (45, 45, 50), -1)
            cv2.rectangle(frame, (stone_x, floor_y - 125), (stone_x + 150, floor_y), C_OUTLINE, 2)
            # Glowing Gold Egyptian Rune on block
            cv2.circle(frame, (stone_x + 75, floor_y - 62), 20, C_GOLD, 2)

            # Rope from stone to pulling Stickman (facing left, pulling stone left)
            hand = draw_stickman(frame, hero_x, floor_y, scale=1.15, walk_phase=t * 5.0,
                                 crouch=0.45, bow_deg=24.0, arm_forward=-0.8, facing=-1)
            cv2.line(frame, hand, (stone_x, floor_y - 45), C_GOLD, 3, cv2.LINE_AA)

            # Sweat droplet falling from brow
            drop_y = int(floor_y - 140 + ((f * 4) % 70))
            cv2.circle(frame, (hero_x - 28, drop_y), 4, C_CYAN, -1)
            draw_upper_title(frame, title)

        # --- SCENE 3: THE WET-SAND ENGINEERING TRICK (3-GHOST MOTION!) ---
        elif scene_id == "scene3_sand_secret":
            # Smooth fast glide to the right!
            stone_x = int(w * 0.22 + p * 360)
            hero_x  = int(stone_x + 210)
            draw_spotlight_stage(frame, hero_x, floor_y, C_CYAN, 0.12, pool_rx=140)
            draw_floor_reflection(frame, hero_x, floor_y)

            # Cyan wet sand glow along the floor
            cv2.line(frame, (int(w * 0.15), floor_y - 2), (int(w * 0.88), floor_y - 2), C_CYAN, 4)
            for wd in water_drops:
                wd["y"] += wd["sp"]
                if wd["y"] > floor_y:
                    wd["y"] = 220
                cv2.line(frame, (wd["x"], int(wd["y"])), (wd["x"], int(wd["y"]) + 14), C_CYAN, 2)

            # 3-Ghost Trails behind fast gliding block & stickman (30%, 18%, 8%)
            for g_i, g_a in [(3, 0.08), (2, 0.18), (1, 0.30)]:
                ghost_ov = frame.copy()
                gx_s = stone_x - g_i * 38
                cv2.rectangle(ghost_ov, (gx_s, floor_y - 115), (gx_s + 135, floor_y), (40, 45, 55), -1)
                cv2.addWeighted(ghost_ov, g_a, frame, 1.0 - g_a, 0, frame)
                draw_stickman(frame, hero_x - g_i * 38, floor_y, scale=1.1, walk_phase=t * 14 - g_i, bow_deg=12.0, alpha=g_a)

            cv2.rectangle(frame, (stone_x, floor_y - 115), (stone_x + 135, floor_y), (50, 55, 65), -1)
            cv2.rectangle(frame, (stone_x, floor_y - 115), (stone_x + 135, floor_y), C_CYAN, 2)
            hand = draw_stickman(frame, hero_x, floor_y, scale=1.1, walk_phase=t * 14, bow_deg=12.0, arm_forward=-0.6)
            cv2.line(frame, (stone_x + 135, floor_y - 45), hand, C_GOLD, 3, cv2.LINE_AA)
            draw_upper_title(frame, title)

        # --- SCENE 4: INSIDE THE SECRET PHARAOH TOMB (GLOWING TORCH) ---
        elif scene_id == "scene4_secret_chamber":
            sx = int(w * 0.28 + p * 260)
            # Stone tomb doorway & hieroglyph walls
            cv2.rectangle(frame, (int(w * 0.68), 210), (int(w * 0.88), floor_y), (18, 15, 15), -1)
            cv2.rectangle(frame, (int(w * 0.68), 210), (int(w * 0.88), floor_y), C_GOLD, 3)
            # Glowing Emerald Mystery Eye inside tomb
            cv2.ellipse(frame, (int(w * 0.78), 360), (34, 18), 0, 0, 360, C_EMERALD, 3)
            cv2.circle(frame, (int(w * 0.78), 360), 9, C_EMERALD, -1)

            draw_spotlight_stage(frame, sx + 50, floor_y, C_CRIMSON, 0.13, pool_rx=130)
            draw_floor_reflection(frame, sx, floor_y)

            hand = draw_stickman(frame, sx, floor_y, scale=1.15, walk_phase=t * 7.0, arm_forward=0.8, arm_raise=0.55)
            # Flaming Torch in Stickman's hand
            tx, ty = hand[0] + 10, hand[1] - 28
            cv2.line(frame, hand, (tx, ty), (70, 90, 130), 6)
            glow = frame.copy()
            cv2.circle(glow, (tx, ty - 12), 68 + int(8 * math.sin(t * 20)), C_CRIMSON, -1)
            cv2.addWeighted(glow, 0.25, frame, 0.75, 0, frame)
            cv2.circle(frame, (tx, ty - 10), 14, C_GOLD, -1)
            cv2.circle(frame, (tx, ty - 8), 7, C_WHITE, -1)
            draw_upper_title(frame, title)

        # --- SCENE 5: 4,500 YEARS LATER (RIM-LIT SILHOUETTE FINALE) ---
        else:
            for sx, sy, ph in stars:
                br = int(140 + 115 * math.sin(t * 2.5 + ph))
                cv2.circle(frame, (sx, sy), 2, (br, br, br), -1)

            draw_noir_pyramid(frame, int(w * 0.5), floor_y, 260, 290, C_GOLD, True)
            draw_spotlight_stage(frame, int(w * 0.5), floor_y, C_GOLD, 0.15, pool_rx=140)
            draw_floor_reflection(frame, int(w * 0.5), floor_y)

            # Iconic Rim-lit Black Silhouette with Glowing Oval Eyes
            draw_stickman(frame, int(w * 0.5), floor_y, scale=1.18, arm_raise=min(0.8, p * 2.0), silhouette=True, eye_scale=1.15)
            draw_upper_title(frame, title)

        vw.write(frame)

    vw.release()

# -------------------------------------------------------------
# 5. MASTER PIPELINE
# -------------------------------------------------------------
def build_history_video():
    print("=" * 65)
    print("🏛️ RENDERING ANCIENT EGYPT HISTORY (NOIR STICKMAN DNA-1)...")
    print("=" * 65)

    work_dir = "output"
    os.makedirs(work_dir, exist_ok=True)

    scene_videos = []
    scene_starts = []
    cur_t = 0.0

    for idx, sc in enumerate(HISTORY_SCENES):
        print(f"⚡ Scene {idx+1}/{len(HISTORY_SCENES)}: {sc['title']}...")
        v_path = os.path.join(work_dir, f"vo_{idx}.mp3")
        c_path = os.path.join(work_dir, f"raw_{idx}.mp4")
        m_path = os.path.join(work_dir, f"merged_{idx}.mp4")

        asyncio.run(record_voice(sc["voice"], v_path))
        dur = get_duration(v_path) + 0.6
        scene_starts.append(cur_t)
        cur_t += dur

        render_history_scene(sc["id"], sc["title"], dur, c_path)

        subprocess.run([
            "ffmpeg", "-y", "-i", c_path, "-i", v_path,
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", m_path
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        scene_videos.append(m_path)

    concat_txt = os.path.join(work_dir, "concat.txt")
    with open(concat_txt, "w") as f:
        for sv in scene_videos:
            f.write(f"file '{os.path.abspath(sv)}'\n")

    stitched = os.path.join(work_dir, "stitched_history.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", concat_txt, "-c", "copy", stitched
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    bgm_path = os.path.join(work_dir, "history_bgm.wav")
    build_history_soundtrack(cur_t + 1.5, scene_starts, bgm_path)

    final_video = os.path.join(work_dir, "final_video.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-i", stitched, "-i", bgm_path,
        "-filter_complex", "[0:a]volume=1.0[vo];[1:a]volume=0.22[bgm];[vo][bgm]amix=inputs=2:duration=first[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        final_video
    ], check=True)

    print(f"🎉 ANCIENT HISTORY VIDEO READY: {final_video} ({os.path.getsize(final_video) // 1024} KB)")

if __name__ == "__main__":
    build_history_video()