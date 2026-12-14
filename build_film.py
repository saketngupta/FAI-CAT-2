import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'): PIL.Image.ANTIALIAS = PIL.Image.Resampling.LANCZOS
import os
import glob
from moviepy.editor import (
    AudioFileClip, VideoFileClip, ImageClip,
    concatenate_videoclips, vfx
)

W, H = 1920, 1080
FPS = 24
GAP = 0.35  # Natural pause (seconds) between speakers

# Map each of the 30 audio lines to (primary_clip_or_slide, optional_secondary_slide_after_ratio)
SCENE_MAP = [
    ("01_VO_Opening.mp3",   "slide:01_Title_Card.png", None),
    ("02_AURA7_Act1.mp3",   "clip:01_AURA7_Greeting.mp4", None),
    ("03_ROHAN_Act1.mp3",   "clip:02_ROHAN_Exhausted.mp4", None),
    ("04_AURA7_Act1.mp3",   "clip:03_AURA7_PrivacyStop.mp4", ("slide:02_Act1_Privacy_Shield.png", 0.45)),
    ("05_ROHAN_Act1.mp3",   "clip:02_ROHAN_Exhausted.mp4", None),
    ("06_AURA7_Act1.mp3",   "clip:05_AURA7_Explaining.mp4", ("slide:02_Act1_Privacy_Shield.png", 0.55)),
    ("07_ROHAN_Act1.mp3",   "clip:04_ROHAN_Excited.mp4", None),

    ("08_AURA7_Act2.mp3",   "clip:05_AURA7_Explaining.mp4", ("slide:03_Act2_Literature_Cards.png", 0.35)),
    ("09_ROHAN_Act2.mp3",   "clip:06_ROHAN_StressedNegotiating.mp4", None),
    ("10_AURA7_Act2.mp3",   "clip:01_AURA7_Greeting.mp4", ("slide:03_Act2_Literature_Cards.png", 0.40)),
    ("11_ROHAN_Act2.mp3",   "clip:04_ROHAN_Excited.mp4", None),
    ("12_AURA7_Act2.mp3",   "clip:07_AURA7_FirmIntegrity.mp4", ("slide:04_Act2_Verification_Badge.png", 0.35)),
    ("13_ROHAN_Act2.mp3",   "clip:08_ROHAN_RelievedThanks.mp4", None),
    ("14_AURA7_Act2.mp3",   "clip:05_AURA7_Explaining.mp4", None),
    ("15_ROHAN_Act2.mp3",   "clip:04_ROHAN_Excited.mp4", None),
    ("16_AURA7_Act2.mp3",   "clip:01_AURA7_Greeting.mp4", None),

    ("17_ROHAN_Act3.mp3",   "clip:06_ROHAN_StressedNegotiating.mp4", None),
    ("18_AURA7_Act3.mp3",   "clip:07_AURA7_FirmIntegrity.mp4", None),
    ("19_ROHAN_Act3.mp3",   "clip:06_ROHAN_StressedNegotiating.mp4", None),
    ("20_AURA7_Act3.mp3",   "clip:05_AURA7_Explaining.mp4", None),
    ("21_ROHAN_Act3.mp3",   "clip:02_ROHAN_Exhausted.mp4", None),
    ("22_AURA7_Act3.mp3",   "clip:05_AURA7_Explaining.mp4", None),
    ("23_ROHAN_Act3.mp3",   "clip:02_ROHAN_Exhausted.mp4", None),
    ("24_AURA7_Act3.mp3",   "clip:01_AURA7_Greeting.mp4", ("slide:05_Act3_Thesis_Highlight.png", 0.30)),

    ("25_ROHAN_Act4.mp3",   "clip:06_ROHAN_StressedNegotiating.mp4", None),
    ("26_AURA7_Act4.mp3",   "clip:07_AURA7_FirmIntegrity.mp4", ("slide:06_Act4_Integrity_Escalation.png", 0.50)),
    ("27_ROHAN_Act4.mp3",   "clip:08_ROHAN_RelievedThanks.mp4", None),
    ("28_AURA7_Act4.mp3",   "clip:01_AURA7_Greeting.mp4", None),
    ("29_ROHAN_Act4.mp3",   "clip:08_ROHAN_RelievedThanks.mp4", None),
    ("30_VO_Closing.mp3",   "slide:07_Closing_Reflection.png", None),
]

loaded_videos = {}
def get_video_pingpong(filename):
    if filename not in loaded_videos:
        path = rf"C:\AURA7\clips\{filename}"
        base = VideoFileClip(path).without_audio().resize((W, H))
        rev = base.fx(vfx.time_mirror)
        loaded_videos[filename] = concatenate_videoclips([base, rev])
    return loaded_videos[filename]

def make_visual_segment(spec, duration):
    kind, name = spec.split(":", 1)
    if kind == "slide":
        return ImageClip(rf"C:\AURA7\slides\{name}").set_duration(duration).resize((W, H))
    else:
        loop_clip = get_video_pingpong(name)
        return loop_clip.fx(vfx.loop, duration=duration)

timeline = []
for audio_file, primary_spec, cutaway in SCENE_MAP:
    audio_path = rf"C:\AURA7\audio\{audio_file}"
    audio = AudioFileClip(audio_path)
    total_dur = audio.duration + GAP

    if cutaway is None:
        vis = make_visual_segment(primary_spec, total_dur)
    else:
        slide_spec, split_ratio = cutaway
        d1 = total_dur * split_ratio
        d2 = total_dur - d1
        v1 = make_visual_segment(primary_spec, d1)
        v2 = make_visual_segment(slide_spec, d2)
        vis = concatenate_videoclips([v1, v2])

    vis = vis.set_audio(audio)
    timeline.append(vis)
    print(f"Assembled {audio_file} ({total_dur:.1f}s)")

final_video = concatenate_videoclips(timeline, method="compose")
out_mp4 = r"C:\AURA7\AURA7_Final.mp4"
print("Rendering final 1080p MP4... (this takes ~2-4 minutes)")
final_video.write_videofile(
    out_mp4,
    fps=FPS,
    codec="libx264",
    audio_codec="aac",
    audio_bitrate="192k",
    preset="medium",
    threads=4
)
print(f"SUCCESS! Final video saved to {out_mp4}")

