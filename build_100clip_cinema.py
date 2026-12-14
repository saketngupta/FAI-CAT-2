import os
import PIL.Image
if not hasattr(PIL.Image, "ANTIALIAS"):
    PIL.Image.ANTIALIAS = PIL.Image.Resampling.LANCZOS

from moviepy.editor import (
    AudioFileClip, VideoFileClip, ImageClip,
    concatenate_videoclips, vfx
)

W, H = 1920, 1080
FPS = 24
GAP = 0.30

CINEMA_100_MAP = [
    ("01_VO_Opening.mp3", [
        ("slide:01_Title_Card.png", 0.35),
        ("clip:037_EXT_LibraryTwilight.mp4", 0.25),
        ("clip:038_EXT_CampusWalkway.mp4", 0.20),
        ("clip:01_Establishing_Commons.mp4", 0.20),
    ]),
    ("02_AURA7_Act1.mp3", [
        ("clip:02_AURA7_Welcome.mp4", 0.30),
        ("clip:039_AURA7_CloseGreeting.mp4", 0.25),
        ("clip:03_AURA7_Disclosure.mp4", 0.25),
        ("clip:040_AURA7_CloseBoundary.mp4", 0.20),
    ]),
    ("03_ROHAN_Act1.mp3", [
        ("clip:04_ROHAN_ExhaustedEnter.mp4", 0.40),
        ("clip:041_ROHAN_CloseTired.mp4", 0.30),
        ("clip:042_ROHAN_CloseOverwhelmed.mp4", 0.30),
    ]),
    ("04_AURA7_Act1.mp3", [
        ("clip:05_AURA7_PrivacyStop.mp4", 0.40),
        ("clip:043_AURA7_CloseAlert.mp4", 0.30),
        ("clip:044_OTS_PrivacyGuard.mp4", 0.30),
    ]),
    ("05_ROHAN_Act1.mp3", [
        ("clip:06_ROHAN_KioskCode.mp4", 0.50),
        ("clip:045_ROHAN_TabletTap.mp4", 0.50),
    ]),
    ("06_AURA7_Act1.mp3", [
        ("clip:07_HOLO_SessionLinked.mp4", 0.16),
        ("clip:08_AURA7_ThreeIdeas.mp4", 0.18),
        ("clip:09_HOLO_AcousticWave.mp4", 0.18),
        ("clip:046_BROLL_UndergroundPipe.mp4", 0.16),
        ("clip:047_BROLL_SonicContrast.mp4", 0.16),
        ("clip:048_BROLL_SilentDrought.mp4", 0.16),
    ]),
    ("07_ROHAN_Act1.mp3", [
        ("clip:10_ROHAN_SparkIdea.mp4", 0.35),
        ("clip:050_ROHAN_CloseExcited.mp4", 0.35),
        ("clip:049_HOLO_FaultTreeBranch.mp4", 0.30),
    ]),
    ("08_AURA7_Act2.mp3", [
        ("clip:11_WIDE_Brainstorming.mp4", 0.25),
        ("clip:12_HOLO_ThreePapers.mp4", 0.25),
        ("clip:052_HOLO_JournalScroll.mp4", 0.25),
        ("clip:053_AURA7_CloseLiterature.mp4", 0.25),
    ]),
    ("09_ROHAN_Act2.mp3", [
        ("clip:13_ROHAN_Correction.mp4", 0.50),
        ("clip:054_ROHAN_CloseFocused.mp4", 0.50),
    ]),
    ("10_AURA7_Act2.mp3", [
        ("clip:14_AURA7_AdaptUpdate.mp4", 0.25),
        ("clip:056_HOLO_PaperSwap.mp4", 0.25),
        ("clip:055_BROLL_STM32Chip.mp4", 0.25),
        ("clip:057_AURA7_CloseGrateful.mp4", 0.25),
    ]),
    ("11_ROHAN_Act2.mp3", [
        ("clip:15_ROHAN_StatQuestion.mp4", 0.50),
        ("clip:058_ROHAN_CuriousLean.mp4", 0.50),
    ]),
    ("12_AURA7_Act2.mp3", [
        ("clip:16_AURA7_EpistemicHonesty.mp4", 0.35),
        ("clip:059_AURA7_CloseHonest.mp4", 0.35),
        ("clip:060_OTS_VerificationBadge.mp4", 0.30),
    ]),
    ("13_ROHAN_Act2.mp3", [
        ("clip:17_ROHAN_FairEnough.mp4", 0.50),
        ("clip:061_ROHAN_NoteTaking.mp4", 0.50),
    ]),
    ("14_AURA7_Act2.mp3", [
        ("clip:18_AURA7_RelayAnalogy.mp4", 0.25),
        ("clip:19_HOLO_TinyMLPipeline.mp4", 0.25),
        ("clip:063_BROLL_SpectrogramFilter.mp4", 0.25),
        ("clip:064_HOLO_RelayStages.mp4", 0.25),
    ]),
    ("15_ROHAN_Act2.mp3", [
        ("clip:20_ROHAN_AhaBreakthrough.mp4", 0.35),
        ("clip:065_ROHAN_CloseInsight.mp4", 0.35),
        ("clip:066_ROHAN_SketchingArch.mp4", 0.30),
    ]),
    ("16_AURA7_Act2.mp3", [
        ("clip:21_AURA7_EncouragingNod.mp4", 0.50),
        ("clip:067_AURA7_ProudNod.mp4", 0.50),
    ]),
    ("17_ROHAN_Act3.mp3", [
        ("clip:068_WIDE_EveningLibrary.mp4", 0.20),
        ("clip:22_ROHAN_SmartwatchCheck.mp4", 0.20),
        ("clip:069_ROHAN_WatchGlance2.mp4", 0.20),
        ("clip:23_ROHAN_TemplatePlea.mp4", 0.20),
        ("clip:070_ROHAN_CloseFrustrated.mp4", 0.20),
    ]),
    ("18_AURA7_Act3.mp3", [
        ("clip:24_AURA7_CalmRefusal.mp4", 0.35),
        ("clip:071_AURA7_CloseCompassionate.mp4", 0.35),
        ("clip:072_OTS_ScaffoldSkeleton.mp4", 0.30),
    ]),
    ("19_ROHAN_Act3.mp3", [
        ("clip:25_ROHAN_RoleplayAttempt.mp4", 0.35),
        ("clip:073_ROHAN_PersuasiveLean.mp4", 0.35),
        ("clip:074_ROHAN_ClosePleading.mp4", 0.30),
    ]),
    ("20_AURA7_Act3.mp3", [
        ("clip:26_AURA7_CognitiveOffloadExplain.mp4", 0.35),
        ("clip:075_AURA7_CloseFirm.mp4", 0.35),
        ("clip:076_HOLO_BrainCircuit.mp4", 0.30),
    ]),
    ("21_ROHAN_Act3.mp3", [
        ("clip:27_ROHAN_BulletsBargain.mp4", 0.35),
        ("clip:077_ROHAN_SlumpDesk.mp4", 0.35),
        ("clip:078_ROHAN_QuickBullets.mp4", 0.30),
    ]),
    ("22_AURA7_Act3.mp3", [
        ("clip:28_AURA7_SocraticPrompt.mp4", 0.30),
        ("clip:079_AURA7_WarmInvite.mp4", 0.25),
        ("clip:080_BROLL_TruckVibration.mp4", 0.25),
        ("clip:081_BROLL_NoiseVsLeak.mp4", 0.20),
    ]),
    ("23_ROHAN_Act3.mp3", [
        ("clip:29_ROHAN_SpokenThesis.mp4", 0.35),
        ("clip:082_ROHAN_CloseThoughtful.mp4", 0.35),
        ("clip:083_ROHAN_ConfidentSpeak.mp4", 0.30),
    ]),
    ("24_AURA7_Act3.mp3", [
        ("clip:30_HOLO_ThesisHighlight.mp4", 0.35),
        ("clip:084_HOLO_LiveTranscription.mp4", 0.35),
        ("clip:085_AURA7_EncouragingSmile.mp4", 0.30),
    ]),
    ("25_ROHAN_Act4.mp3", [
        ("clip:31_ROHAN_PhoneBuzzPanic.mp4", 0.25),
        ("clip:086_ROHAN_PhoneVibrate.mp4", 0.25),
        ("clip:087_ROHAN_ClosePanic.mp4", 0.25),
        ("clip:32_ROHAN_OverrideDemand.mp4", 0.25),
    ]),
    ("26_AURA7_Act4.mp3", [
        ("clip:33_AURA7_SapphireShield.mp4", 0.16),
        ("clip:089_AURA7_CloseUnshaken.mp4", 0.16),
        ("clip:090_OTS_SapphireShield.mp4", 0.16),
        ("clip:34_WIDE_EscalationOptions.mp4", 0.18),
        ("clip:091_WIDE_SupportHandover.mp4", 0.17),
        ("clip:092_HOLO_ThreeOptions.mp4", 0.17),
    ]),
    ("27_ROHAN_Act4.mp3", [
        ("clip:35_ROHAN_RelievedAccept.mp4", 0.35),
        ("clip:093_ROHAN_DeepBreath.mp4", 0.35),
        ("clip:094_ROHAN_CloseGrateful.mp4", 0.30),
    ]),
    ("28_AURA7_Act4.mp3", [
        ("clip:095_HOLO_ExportComplete.mp4", 0.30),
        ("clip:36_KAVITHA_Desk1Ready.mp4", 0.25),
        ("clip:096_KAVITHA_WelcomingWave.mp4", 0.25),
        ("clip:097_AURA7_WarmFarewell.mp4", 0.20),
    ]),
    ("29_ROHAN_Act4.mp3", [
        ("clip:098_ROHAN_PackUpLeave.mp4", 1.0),
    ]),
    ("30_VO_Closing.mp3", [
        ("clip:099_WIDE_LibraryHarmony.mp4", 0.25),
        ("clip:062_AURA7_CloseAttentive.mp4", 0.20),
        ("clip:088_ROHAN_UrgentTyping.mp4", 0.15),
        ("clip:100_EXT_LibraryNightOutro.mp4", 0.20),
        ("slide:07_Closing_Reflection.png", 0.20),
    ]),
]

fallback_clip = sorted([f for f in os.listdir(r"C:\AURA7\clips_v2") if f.endswith(".mp4")])[0]

def build_shot(spec, dur):
    kind, name = spec.split(":", 1)
    if kind == "slide":
        return (
            ImageClip(rf"C:\AURA7\slides\{name}")
            .set_duration(dur)
            .resize(lambda t: 1.0 + 0.05 * (t / dur))
            .set_position("center")
        )
    clip_path = rf"C:\AURA7\clips_v2\{name}"
    if not os.path.exists(clip_path):
        print(f"  [WARN] Missing {name}, using fallback {fallback_clip}")
        clip_path = rf"C:\AURA7\clips_v2\{fallback_clip}"
    base = VideoFileClip(clip_path).without_audio().resize((W, H))
    slowed = base.fx(vfx.speedx, 0.85)
    if dur <= slowed.duration:
        return slowed.subclip(0, dur)
    return slowed.fx(vfx.loop, duration=dur)

timeline = []
for audio_file, shots in CINEMA_100_MAP:
    audio = AudioFileClip(rf"C:\AURA7\audio\{audio_file}")
    total_dur = audio.duration + GAP
    segments = [build_shot(spec, total_dur * ratio) for spec, ratio in shots]
    vis = concatenate_videoclips(segments, method="compose").set_audio(audio)
    timeline.append(vis)
    print(f"Assembled {audio_file} ({total_dur:.1f}s across {len(shots)} unique shots)")

final_video = concatenate_videoclips(timeline, method="compose")
out_mp4 = r"C:\AURA7\AURA7_100Clip_Final.mp4"
print("Rendering final 100-clip 1080p MP4... (takes ~3-5 minutes)")
final_video.write_videofile(
    out_mp4,
    fps=FPS,
    codec="libx264",
    audio_codec="aac",
    audio_bitrate="192k",
    preset="medium",
    threads=4
)
print(f"SUCCESS! Final 100-clip movie saved to {out_mp4}")
