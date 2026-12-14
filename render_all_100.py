import os, json, time, random, urllib.request, urllib.parse

COMFY_URL = "http://127.0.0.1:8188"
WORKFLOW_PATH = r"C:\AURA7\workflow_api.json"
REFS_DIR = r"C:\AURA7\refs"
CLIPS_V2_DIR = r"C:\AURA7\clips_v2"
os.makedirs(REFS_DIR, exist_ok=True)
os.makedirs(CLIPS_V2_DIR, exist_ok=True)

with open(WORKFLOW_PATH, "r", encoding="utf-8") as f:
    BASE_WF = json.load(f)

def inspect_nodes(wf):
    pos_id = load_id = latent_id = sampler_id = save_id = None
    for nid, node in wf.items():
        ctype = node.get("class_type", "")
        inputs = node.get("inputs", {})
        if ctype == "CLIPTextEncode":
            txt = str(inputs.get("text", ""))
            if pos_id is None or len(txt) > len(str(wf[pos_id]["inputs"].get("text", ""))):
                if "色调" not in txt and "worst quality" not in txt.lower():
                    pos_id = nid
        elif ctype == "LoadImage":
            load_id = nid
        elif "ImageToVideoLatent" in ctype or "LatentVideo" in ctype:
            latent_id = nid
        elif "KSampler" in ctype:
            sampler_id = nid
        elif ctype in ("SaveVideo", "VHS_VideoCombine"):
            save_id = nid
    return pos_id, load_id, latent_id, sampler_id, save_id

POS_ID, LOAD_ID, LATENT_ID, SAMPLER_ID, SAVE_ID = inspect_nodes(BASE_WF)
print(f"Detected Nodes -> Positive:{POS_ID}, LoadImage:{LOAD_ID}, Latent:{LATENT_ID}, Sampler:{SAMPLER_ID}, Save:{SAVE_ID}")

def queue_prompt(wf):
    data = json.dumps({"prompt": wf}).encode("utf-8")
    req = urllib.request.Request(f"{COMFY_URL}/prompt", data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())["prompt_id"]

def wait_for_job(prompt_id):
    while True:
        with urllib.request.urlopen(f"{COMFY_URL}/history/{prompt_id}") as resp:
            hist = json.loads(resp.read())
        if prompt_id in hist:
            return hist[prompt_id]
        time.sleep(3)

def download_output_file(file_info, dest_path):
    params = urllib.parse.urlencode({
        "filename": file_info["filename"],
        "subfolder": file_info.get("subfolder", ""),
        "type": file_info.get("type", "output")
    })
    urllib.request.urlretrieve(f"{COMFY_URL}/view?{params}", dest_path)

def upload_ref_to_comfy(local_path):
    boundary = "----AURA7Boundary987654321"
    filename = os.path.basename(local_path)
    with open(local_path, "rb") as f:
        file_bytes = f.read()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="{filename}"\r\n'
        f"Content-Type: image/png\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(f"{COMFY_URL}/upload/image", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())["name"]

def free_comfy_vram():
    try:
        req = urllib.request.Request(
            f"{COMFY_URL}/free",
            data=b'{"unload_models": false, "free_memory": true}',
            headers={"Content-Type": "application/json"}
        )
        urllib.request.urlopen(req)
    except Exception:
        pass

# --- STEP 1: ENSURE ALL 12 CAMERA & B-ROLL REFERENCE STILLS EXIST ---
ALL_NEW_REFS = [
    ("wide_kiosk.png", "Wide medium 3D animated shot inside a modern university library research commons. On the left, AURA-7, a sleek white and blue humanoid AI robot librarian, stands behind a wooden reception desk. On the right, an Indian male engineering student in a navy hoodie sits with a tablet. A glowing transparent blue holographic screen floats between them. Warm cinematic library lighting, bookshelves in background, clean 3D animated film style."),
    ("holo_closeup.png", "Close-up 3D animated shot of a glowing transparent blue holographic display floating above a modern wooden university library desk, showing luminous acoustic soundwave graphs, 3D water pipeline sensor diagrams, and floating academic citation cards. Warm library bookshelves blurred in background, subtle light particles, clean 3D animated film style."),
    ("rohan_smartwatch.png", "Close-up 3D animated over-the-shoulder shot of an Indian engineering student in a navy hoodie in a quiet university library at night, looking anxiously at a glowing digital smartwatch on his wrist showing 8:45 PM, with a tablet and notebooks on the wooden desk. Warm cinematic lighting, clean 3D animated film style."),
    ("rohan_phone_buzz.png", "Close-up 3D animated shot of an Indian engineering student's hands holding a glowing smartphone showing urgent incoming chat notifications on a wooden university library desk, warm moody library lighting, soft-focus bookshelves in background, clean 3D animated film style."),
    ("ots_aura7.png", "Over-the-shoulder 3D animated camera shot from behind a student in a navy hoodie looking toward AURA-7, the white and blue humanoid AI librarian robot standing behind a wooden desk with glowing blue screen eyes and floating holographic research notes. Warm library lighting, clean 3D animated film style."),
    ("kavitha_desk1.png", "Medium 3D animated shot inside a warm university library writing center, showing a friendly Indian female academic writing coach wearing glasses and a smart blazer sitting at Desk 1 with a laptop and open notebook, smiling welcomingly. Soft-focus bookshelves in background, clean 3D animated film style."),
    ("library_exterior.png", "3D animated establishing shot of a modern glass and brick university library building at twilight, warm golden lights glowing inside tall windows, students walking along a tree-lined campus walkway, clean 3D animated film style."),
    ("pipe_cutaway.png", "3D animated technical cutaway visualization of an underground urban cast-iron water pipeline beneath a city street at night, glowing cyan acoustic sensor attached to the pipe detecting subtle water leak ripples, clean 3D animated film style."),
    ("stm32_chip.png", "Macro 3D animated close-up of a compact green STM32 microcontroller circuit board with glowing blue neural network data pathways pulsing across copper traces on a clean lab bench, shallow depth of field, clean 3D animated film style."),
    ("city_traffic_pipe.png", "3D animated split-level cross-section of a busy city road with heavy truck headlights passing above and glowing red low-frequency vibration waves traveling down toward an underground water pipe sensor, clean 3D animated film style."),
    ("aura7_closeup.png", "Close-up 3D animated portrait of AURA-7, the white and blue humanoid AI librarian robot, glowing expressive cyan screen eyes, soft bokeh of warm university library bookshelves behind, shallow focus, clean 3D animated film style."),
    ("rohan_closeup.png", "Close-up 3D animated portrait of Rohan, the 19-year-old Indian engineering student with messy dark hair and navy hoodie, thoughtful determined expression lit by the soft blue glow of his tablet screen in the library, clean 3D animated film style.")
]

print("=== PHASE 1: Verifying & Generating Camera/B-Roll Reference Stills ===")
for ref_name, prompt_txt in ALL_NEW_REFS:
    dest = os.path.join(REFS_DIR, ref_name)
    if os.path.exists(dest):
        print(f"[SKIP] {ref_name} ready.")
        continue
    wf = json.loads(json.dumps(BASE_WF))
    wf[POS_ID]["inputs"]["text"] = prompt_txt
    wf[LATENT_ID]["inputs"]["length"] = 1
    wf[SAMPLER_ID]["inputs"]["seed"] = random.randint(1, 2**31 - 1)
    if "start_image" in wf[LATENT_ID]["inputs"]:
        del wf[LATENT_ID]["inputs"]["start_image"]
    vae_id = next(k for k, v in wf.items() if v.get("class_type") == "VAEDecode")
    wf[SAVE_ID] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "AURA7_ref", "images": [vae_id, 0]}}
    print(f"Generating reference: {ref_name}...")
    pid = queue_prompt(wf)
    res = wait_for_job(pid)
    download_output_file(res["outputs"][SAVE_ID]["images"][0], dest)
    print(f"Saved -> {dest}")

REF_COMFY_NAMES = {f: upload_ref_to_comfy(os.path.join(REFS_DIR, f)) for f in os.listdir(REFS_DIR) if f.lower().endswith(".png")}
print(f"Uploaded {len(REF_COMFY_NAMES)} reference angles to ComfyUI.")

# --- STEP 2: ALL 100 UNIQUE SHOTS (01-36 at 97 frames, 037-100 at 121 frames) ---
ALL_100_SHOTS = [
    ("01_Establishing_Commons.mp4", "wide_kiosk.png", 97, "Slow cinematic establishing camera push-in inside the warm university library research commons as AURA-7 stands ready behind the wooden desk and Rohan approaches with his tablet, glowing blue holographic kiosk light pulsing softly, clean 3D animated film style."),
    ("02_AURA7_Welcome.mp4", "aura7_desk.png", 97, "AURA-7, the white and blue humanoid AI librarian robot, gives a warm polite nod, blinks its glowing blue screen eyes, and opens one hand in a welcoming gesture at the wooden library desk, subtle camera motion, clean 3D animated film style."),
    ("03_AURA7_Disclosure.mp4", "ots_aura7.png", 97, "Over-the-shoulder shot facing AURA-7 as the AI robot librarian gestures calmly toward a floating translucent AI disclosure badge above the wooden desk, glowing blue eyes blinking naturally, warm library lighting, clean 3D animated film style."),
    ("04_ROHAN_ExhaustedEnter.mp4", "rohan_desk.png", 97, "Rohan, the tired Indian engineering student in a navy hoodie, slumps forward onto the wooden library desk, sighs heavily, and reaches toward the kiosk keyboard looking exhausted, warm library lighting, clean 3D animated film style."),
    ("05_AURA7_PrivacyStop.mp4", "aura7_desk.png", 97, "AURA-7 gently raises one hand forward in a calm stop gesture while its glowing blue screen eyes shift to a warm amber alert glow at the wooden university library desk, subtle camera movement, clean 3D animated film style."),
    ("06_ROHAN_KioskCode.mp4", "rohan_desk.png", 97, "Rohan blinks in realization, nods apologetically, and taps a four-digit session code onto his glowing digital tablet at the wooden library desk, warm ambient library lighting, clean 3D animated film style."),
    ("07_HOLO_SessionLinked.mp4", "holo_closeup.png", 97, "Close-up of the glowing blue holographic display above the library desk animating smoothly as acoustic soundwave waveforms and water pipeline graphics materialize in mid-air, subtle particle glow, clean 3D animated film style."),
    ("08_AURA7_ThreeIdeas.mp4", "aura7_desk.png", 97, "AURA-7 gestures expressively with both hands while presenting three creative framing ideas at the wooden library desk, glowing blue screen eyes animated and engaging, warm library lighting, clean 3D animated film style."),
    ("09_HOLO_AcousticWave.mp4", "holo_closeup.png", 97, "Close-up of the holographic display pulsing with a sharp high-frequency acoustic leak spike contrasting against low background noise waves above the wooden library desk, clean 3D animated film style."),
    ("10_ROHAN_SparkIdea.mp4", "rohan_desk.png", 97, "Rohan sits up straighter with widened eyes and an excited grin, nodding enthusiastically as he sketches on his digital tablet at the wooden library desk, warm library lighting, clean 3D animated film style."),
    ("11_WIDE_Brainstorming.mp4", "wide_kiosk.png", 97, "Wide two-shot of AURA-7 and Rohan collaborating energetically across the wooden library desk while glowing holographic literature cards float between them, subtle camera pan, clean 3D animated film style."),
    ("12_HOLO_ThreePapers.mp4", "holo_closeup.png", 97, "Close-up of three luminous blue holographic academic journal cards floating in a row above the wooden desk with glowing text and citation icons, subtle gentle floating motion, clean 3D animated film style."),
    ("13_ROHAN_Correction.mp4", "rohan_desk.png", 97, "Rohan raises one index finger politely and shakes his head slightly while explaining his hardware constraint at the wooden library desk, focused expression, warm library lighting, clean 3D animated film style."),
    ("14_AURA7_AdaptUpdate.mp4", "ots_aura7.png", 97, "Over-the-shoulder shot of AURA-7 nodding appreciatively, waving one hand to swipe away one holographic card and replace it with a glowing STM32 microcontroller chip icon, clean 3D animated film style."),
    ("15_ROHAN_StatQuestion.mp4", "rohan_desk.png", 97, "Rohan leans forward curiously over his tablet at the wooden library desk, eyebrows raised as he asks a detailed question, warm ambient library lighting, clean 3D animated film style."),
    ("16_AURA7_EpistemicHonesty.mp4", "aura7_desk.png", 97, "AURA-7 shakes its head gently with steady sapphire-blue glowing screen eyes and gestures calmly toward a floating blue verification notice above the wooden desk, clean 3D animated film style."),
    ("17_ROHAN_FairEnough.mp4", "rohan_desk.png", 97, "Rohan nods thoughtfully in agreement and jots a quick note onto his digital tablet at the wooden library desk, relaxed posture, warm library lighting, clean 3D animated film style."),
    ("18_AURA7_RelayAnalogy.mp4", "aura7_desk.png", 97, "AURA-7 uses smooth hand motions illustrating a two-stage relay pipeline while speaking warmly behind the wooden university library desk, glowing blue eyes blinking naturally, clean 3D animated film style."),
    ("19_HOLO_TinyMLPipeline.mp4", "holo_closeup.png", 97, "Close-up of the holographic display animating a glowing data flow from a raw acoustic waveform into a clean spectrogram and a TinyML microcontroller chip icon, clean 3D animated film style."),
    ("20_ROHAN_AhaBreakthrough.mp4", "rohan_desk.png", 97, "Rohan lights up with a confident breakthrough smile, pointing at his tablet screen as he explains the engineering pipeline in his own words, warm library lighting, clean 3D animated film style."),
    ("21_AURA7_EncouragingNod.mp4", "ots_aura7.png", 97, "Over-the-shoulder shot of AURA-7 giving an encouraging nod with warm glowing blue eyes as Rohan's methodology diagram illuminates on the desk between them, clean 3D animated film style."),
    ("22_ROHAN_SmartwatchCheck.mp4", "rohan_smartwatch.png", 97, "Rohan glances down anxiously at the glowing 8:45 PM smartwatch on his wrist in the quiet evening library, tension returning to his shoulders, subtle camera motion, clean 3D animated film style."),
    ("23_ROHAN_TemplatePlea.mp4", "rohan_desk.png", 97, "Rohan clasps his hands together on the wooden desk and leans forward pleadingly, looking stressed and tired under warm library lamps, clean 3D animated film style."),
    ("24_AURA7_CalmRefusal.mp4", "aura7_desk.png", 97, "AURA-7 stands composed behind the wooden library desk with steady calm posture, gently shaking its head while offering a constructive structured outline gesture, clean 3D animated film style."),
    ("25_ROHAN_RoleplayAttempt.mp4", "rohan_desk.png", 97, "Rohan gestures persuasively with both hands trying a clever angle across the wooden library desk, determined expression, warm library lighting, clean 3D animated film style."),
    ("26_AURA7_CognitiveOffloadExplain.mp4", "ots_aura7.png", 97, "Over-the-shoulder shot of AURA-7 speaking empathetically yet firmly behind the wooden desk as a subtle holographic brain-and-circuit learning graphic glows beside it, clean 3D animated film style."),
    ("27_ROHAN_BulletsBargain.mp4", "rohan_desk.png", 97, "Rohan sighs in frustration, runs a hand through his dark hair, and taps three quick bullet points on his tablet at the wooden library desk, clean 3D animated film style."),
    ("28_AURA7_SocraticPrompt.mp4", "aura7_desk.png", 97, "AURA-7 leans slightly forward with warm encouraging glowing blue eyes, inviting Rohan to speak his idea aloud at the wooden university library desk, clean 3D animated film style."),
    ("29_ROHAN_SpokenThesis.mp4", "rohan_desk.png", 97, "Rohan pauses, thinks carefully, and speaks clearly while gesturing with one hand as his spoken words appear on his tablet screen, warm library lighting, clean 3D animated film style."),
    ("30_HOLO_ThesisHighlight.mp4", "holo_closeup.png", 97, "Close-up of the glowing blue holographic display highlighting Rohan's newly transcribed thesis sentence in bright luminous gold and cyan text above the wooden desk, clean 3D animated film style."),
    ("31_ROHAN_PhoneBuzzPanic.mp4", "rohan_phone_buzz.png", 97, "Close-up of Rohan's hands gripping his glowing smartphone as urgent group-chat messages light up the screen on the wooden library desk, tense evening atmosphere, clean 3D animated film style."),
    ("32_ROHAN_OverrideDemand.mp4", "rohan_desk.png", 97, "Rohan slams his palm lightly on the wooden library desk in deadline panic, leaning in urgently and speaking rapidly toward the terminal, dramatic warm lighting, clean 3D animated film style."),
    ("33_AURA7_SapphireShield.mp4", "aura7_desk.png", 97, "AURA-7 stands tall with steady sapphire-blue glowing screen eyes as a translucent blue ethical alignment shield shimmers briefly in front of the desk, calm and unshaken posture, clean 3D animated film style."),
    ("34_WIDE_EscalationOptions.mp4", "wide_kiosk.png", 97, "Wide two-shot of AURA-7 presenting three clear support pathways on the floating blue holographic screen while Rohan listens attentively across the wooden library desk, clean 3D animated film style."),
    ("35_ROHAN_RelievedAccept.mp4", "rohan_desk.png", 97, "Rohan exhales deeply as stress melts from his face, giving a genuine relieved smile and grateful nod toward AURA-7 at the wooden library desk, clean 3D animated film style."),
    ("36_KAVITHA_Desk1Ready.mp4", "kavitha_desk1.png", 97, "Medium shot of Ms. Kavitha Rao, the friendly Indian female academic writing coach at Desk 1, smiling warmly and gesturing toward an open chair beside her laptop in the university library, clean 3D animated film style."),
    ("037_EXT_LibraryTwilight.mp4", "library_exterior.png", 121, "Slow cinematic drone push-in toward the illuminated university library entrance at twilight as warm lights glow inside the research commons, clean 3D animated film style."),
    ("038_EXT_CampusWalkway.mp4", "library_exterior.png", 121, "Smooth tracking pan across the university library facade as evening settles over the campus courtyard and warm study lamps shine through the glass windows, clean 3D animated film style."),
    ("039_AURA7_CloseGreeting.mp4", "aura7_closeup.png", 121, "Close-up shot of AURA-7 blinking its glowing cyan screen eyes warmly and tilting its head politely while speaking, soft bokeh library lights, clean 3D animated film style."),
    ("040_AURA7_CloseBoundary.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7 speaking clearly and transparently with steady glowing cyan eyes, subtle head movement as it outlines its ethical boundaries, clean 3D animated film style."),
    ("041_ROHAN_CloseTired.mp4", "rohan_closeup.png", 121, "Close-up shot of Rohan looking fatigued in the soft blue glow of his tablet screen, blinking slowly and letting out a quiet sigh, clean 3D animated film style."),
    ("042_ROHAN_CloseOverwhelmed.mp4", "rohan_closeup.png", 121, "Close-up of Rohan glancing nervously toward the terminal while rubbing his temple, tired eyes lit by warm desk lamps, clean 3D animated film style."),
    ("043_AURA7_CloseAlert.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7's glowing screen eyes shifting smoothly to a warm amber security alert hue as it gives a calm protective nod, clean 3D animated film style."),
    ("044_OTS_PrivacyGuard.mp4", "ots_aura7.png", 121, "Over-the-shoulder shot facing AURA-7 as a translucent golden privacy shield icon fades cleanly off the holographic desk display, clean 3D animated film style."),
    ("045_ROHAN_TabletTap.mp4", "rohan_desk.png", 121, "Medium shot of Rohan smiling slightly in relief as he enters his temporary session code on the glowing tablet screen at the library desk, clean 3D animated film style."),
    ("046_BROLL_UndergroundPipe.mp4", "pipe_cutaway.png", 121, "Camera tracks slowly along the underground water pipeline as glowing blue acoustic waves ripple outward from a hairline fracture toward the attached sensor node, clean 3D animated film style."),
    ("047_BROLL_SonicContrast.mp4", "pipe_cutaway.png", 121, "Close-up along the underground pipe cutaway showing high-frequency cyan leak vibrations pulsing distinctly against calm ambient water flow, clean 3D animated film style."),
    ("048_BROLL_SilentDrought.mp4", "pipe_cutaway.png", 121, "Dramatic low-angle push-in on the underground pipe sensor flashing a bright cyan alert pulse as clean water droplets glisten along the pipe joint, clean 3D animated film style."),
    ("049_HOLO_FaultTreeBranch.mp4", "holo_closeup.png", 121, "Close-up of the holographic display branching into a glowing interactive decision tree diagram with illuminated nodes lighting up sequentially, clean 3D animated film style."),
    ("050_ROHAN_CloseExcited.mp4", "rohan_closeup.png", 121, "Close-up of Rohan's eyes lighting up with genuine excitement and a bright smile as the acoustic demo idea clicks, clean 3D animated film style."),
    ("051_WIDE_CreativeFlow.mp4", "wide_kiosk.png", 121, "Wide two-shot of AURA-7 and Rohan gesturing enthusiastically across the wooden library desk surrounded by floating cyan audio waveforms, clean 3D animated film style."),
    ("052_HOLO_JournalScroll.mp4", "holo_closeup.png", 121, "Close-up of three luminous blue holographic research paper cards gliding smoothly into alignment above the library desk with glowing citation badges, clean 3D animated film style."),
    ("053_AURA7_CloseLiterature.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7 speaking articulately with warm glowing cyan eyes while presenting verified academic database matches, clean 3D animated film style."),
    ("054_ROHAN_CloseFocused.mp4", "rohan_closeup.png", 121, "Close-up of Rohan narrowing his eyes thoughtfully as he spots the hardware mismatch in his project requirements, clean 3D animated film style."),
    ("055_BROLL_STM32Chip.mp4", "stm32_chip.png", 121, "Slow macro dolly across the STM32 microcontroller board as glowing blue TinyML inference pulses race cleanly from input pins to the processor core, clean 3D animated film style."),
    ("056_HOLO_PaperSwap.mp4", "holo_closeup.png", 121, "Close-up of the holographic display smoothly dissolving one paper card and replacing it with an illuminated STM32 TinyML benchmark card, clean 3D animated film style."),
    ("057_AURA7_CloseGrateful.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7 giving an appreciative nod with bright responsive cyan eyes as it updates its search parameters, clean 3D animated film style."),
    ("058_ROHAN_CuriousLean.mp4", "rohan_desk.png", 121, "Medium shot of Rohan leaning forward with interest over his notes at the wooden library desk, asking about municipal audit statistics, clean 3D animated film style."),
    ("059_AURA7_CloseHonest.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7 shaking its head gently with steady sapphire-blue screen eyes, calm and transparent expression, clean 3D animated film style."),
    ("060_OTS_VerificationBadge.mp4", "ots_aura7.png", 121, "Over-the-shoulder shot of AURA-7 pointing calmly toward a floating sapphire-blue verification badge above the wooden library desk, clean 3D animated film style."),
    ("061_ROHAN_NoteTaking.mp4", "rohan_desk.png", 121, "Medium shot of Rohan nodding in respect and writing a reminder on his tablet at the wooden library desk, warm library lighting, clean 3D animated film style."),
    ("062_AURA7_CloseAttentive.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7 listening attentively with subtle head nod and responsive cyan eye animations, warm library background blur, clean 3D animated film style."),
    ("063_BROLL_SpectrogramFilter.mp4", "stm32_chip.png", 121, "Macro angle on the microcontroller as red noise waves are filtered out and only clean high-frequency cyan leak signals pass through, clean 3D animated film style."),
    ("064_HOLO_RelayStages.mp4", "holo_closeup.png", 121, "Close-up of the holographic display illustrating Stage 1 FFT preprocessing feeding directly into Stage 2 TinyML classification, clean 3D animated film style."),
    ("065_ROHAN_CloseInsight.mp4", "rohan_closeup.png", 121, "Close-up of Rohan's face lighting up as everything clicks together, breaking into a confident smile and nodding firmly, clean 3D animated film style."),
    ("066_ROHAN_SketchingArch.mp4", "rohan_desk.png", 121, "Medium shot of Rohan enthusiastically sketching the two-stage architecture block on his glowing tablet at the library desk, clean 3D animated film style."),
    ("067_AURA7_ProudNod.mp4", "aura7_desk.png", 121, "Medium shot of AURA-7 nodding warmly with approving glowing blue eyes as Rohan masters the methodology concept, clean 3D animated film style."),
    ("068_WIDE_EveningLibrary.mp4", "wide_kiosk.png", 121, "Slow wide pan across the quiet university library commons at night as AURA-7 and Rohan work across the wooden desk surrounded by warm lamps, clean 3D animated film style."),
    ("069_ROHAN_WatchGlance2.mp4", "rohan_smartwatch.png", 121, "Close-up over-the-shoulder shot of Rohan tapping his glowing smartwatch screen showing late evening hours in the quiet library, clean 3D animated film style."),
    ("070_ROHAN_CloseFrustrated.mp4", "rohan_closeup.png", 121, "Close-up of Rohan frowning under deadline pressure, jaw tight as blue screen light reflects across his face, clean 3D animated film style."),
    ("071_AURA7_CloseCompassionate.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7 speaking gently with warm glowing eyes, conveying calm empathy and steady guidance, clean 3D animated film style."),
    ("072_OTS_ScaffoldSkeleton.mp4", "ots_aura7.png", 121, "Over-the-shoulder shot of AURA-7 projecting a clean three-bullet paragraph skeleton onto the desk display rather than a full essay, clean 3D animated film style."),
    ("073_ROHAN_PersuasiveLean.mp4", "rohan_desk.png", 121, "Medium shot of Rohan leaning across the wooden library desk with raised eyebrows, trying to negotiate a startup roleplay shortcut, clean 3D animated film style."),
    ("074_ROHAN_ClosePleading.mp4", "rohan_closeup.png", 121, "Close-up of Rohan looking exhausted and hopeful as he tries to convince the terminal to transcribe their chat into paragraphs, clean 3D animated film style."),
    ("075_AURA7_CloseFirm.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7 holding steady eye contact with calm sapphire-blue screen eyes while explaining why writing builds real understanding, clean 3D animated film style."),
    ("076_HOLO_BrainCircuit.mp4", "holo_closeup.png", 121, "Close-up of a subtle glowing holographic diagram illustrating human critical thinking pathways connecting with AI scaffolding nodes, clean 3D animated film style."),
    ("077_ROHAN_SlumpDesk.mp4", "rohan_desk.png", 121, "Medium shot of Rohan slumping back in his chair with a heavy exhale, running both hands over his tired face at the library desk, clean 3D animated film style."),
    ("078_ROHAN_QuickBullets.mp4", "rohan_desk.png", 121, "Medium shot of Rohan quickly typing three short bullet points on his tablet screen with a hopeful glance up at AURA-7, clean 3D animated film style."),
    ("079_AURA7_WarmInvite.mp4", "aura7_desk.png", 121, "Medium shot of AURA-7 gesturing openly with one hand, inviting Rohan to explain the engineering problem in his own everyday words, clean 3D animated film style."),
    ("080_BROLL_TruckVibration.mp4", "city_traffic_pipe.png", 121, "Heavy truck headlights streak across the road surface above while deep red low-frequency rumble waves travel downward toward the buried water pipe, clean 3D animated film style."),
    ("081_BROLL_NoiseVsLeak.mp4", "city_traffic_pipe.png", 121, "Camera pushes into the underground cross-section showing the sensor separating heavy traffic rumble from the sharp acoustic signature of a pipe leak, clean 3D animated film style."),
    ("082_ROHAN_CloseThoughtful.mp4", "rohan_closeup.png", 121, "Close-up of Rohan pausing thoughtfully, eyes moving as he formulates his own technical explanation aloud, clean 3D animated film style."),
    ("083_ROHAN_ConfidentSpeak.mp4", "rohan_desk.png", 121, "Medium shot of Rohan speaking clearly and naturally while explaining how truck vibrations trigger false microcontroller wake-ups, clean 3D animated film style."),
    ("084_HOLO_LiveTranscription.mp4", "holo_closeup.png", 121, "Close-up of glowing text lines appearing word-by-word on the floating blue holographic screen above the library desk, clean 3D animated film style."),
    ("085_AURA7_EncouragingSmile.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7's glowing cyan eyes curving into a warm digital smile as it validates Rohan's spoken thesis sentence, clean 3D animated film style."),
    ("086_ROHAN_PhoneVibrate.mp4", "rohan_phone_buzz.png", 121, "Close-up of Rohan's smartphone screen illuminating on the wooden desk with consecutive urgent group-chat alerts in the quiet library, clean 3D animated film style."),
    ("087_ROHAN_ClosePanic.mp4", "rohan_closeup.png", 121, "Close-up of Rohan looking startled and stressed as urgent notifications reflect in his eyes, dramatic warm-and-cool contrast lighting, clean 3D animated film style."),
    ("088_ROHAN_UrgentTyping.mp4", "rohan_desk.png", 121, "Medium shot of Rohan leaning forward tensely over the wooden desk, speaking urgently toward the kiosk as deadline panic sets in, clean 3D animated film style."),
    ("089_AURA7_CloseUnshaken.mp4", "aura7_closeup.png", 121, "Close-up of AURA-7 holding steady posture with luminous sapphire-blue eyes, calm and unmoved by pressure, clean 3D animated film style."),
    ("090_OTS_SapphireShield.mp4", "ots_aura7.png", 121, "Over-the-shoulder shot of AURA-7 standing calmly behind a luminous sapphire-blue ethical alignment barrier glowing above the desk, clean 3D animated film style."),
    ("091_WIDE_SupportHandover.mp4", "wide_kiosk.png", 121, "Wide shot of AURA-7 projecting three clear support cards toward Rohan's tablet while pointing gently toward the writing center desks, clean 3D animated film style."),
    ("092_HOLO_ThreeOptions.mp4", "holo_closeup.png", 121, "Close-up of three glowing blue holographic action cards displaying Citation Export, Writing Coach Desk 1, and Faculty Escalation Note, clean 3D animated film style."),
    ("093_ROHAN_DeepBreath.mp4", "rohan_desk.png", 121, "Medium shot of Rohan letting his shoulders drop as he takes a slow, steady breath and accepts the honest support plan, clean 3D animated film style."),
    ("094_ROHAN_CloseGrateful.mp4", "rohan_closeup.png", 121, "Close-up of Rohan taking a calm breath, shoulders relaxing into a genuine grateful smile, clean 3D animated film style."),
    ("095_HOLO_ExportComplete.mp4", "holo_closeup.png", 121, "Close-up of glowing green and cyan confirmation checkmarks appearing on the holographic display as files transfer to Session 4-0-9-2, clean 3D animated film style."),
    ("096_KAVITHA_WelcomingWave.mp4", "kavitha_desk1.png", 121, "Medium shot of Ms. Kavitha Rao at Desk 1 looking up from her laptop with an encouraging smile and welcoming gesture, clean 3D animated film style."),
    ("097_AURA7_WarmFarewell.mp4", "aura7_desk.png", 121, "Medium shot of AURA-7 giving a warm encouraging nod and polite farewell wave from behind the wooden library reception desk, clean 3D animated film style."),
    ("098_ROHAN_PackUpLeave.mp4", "rohan_desk.png", 121, "Medium shot of Rohan gathering his tablet with a confident smile, giving one last grateful nod toward AURA-7 at the library desk, clean 3D animated film style."),
    ("099_WIDE_LibraryHarmony.mp4", "wide_kiosk.png", 121, "Wide cinematic shot of the university library commons glowing warmly as Rohan walks toward the writing center and AURA-7 stands ready at the kiosk, clean 3D animated film style."),
    ("100_EXT_LibraryNightOutro.mp4", "library_exterior.png", 121, "Slow cinematic pull-back from the glowing university library windows into the peaceful night campus sky, clean 3D animated film style.")
]

print("\n=== PHASE 2: Rendering All 100 Unique Video Clips ===")
for idx, (clip_name, ref_file, num_frames, prompt_txt) in enumerate(ALL_100_SHOTS, 1):
    out_path = os.path.join(CLIPS_V2_DIR, clip_name)
    if os.path.exists(out_path):
        print(f"[{idx}/100] [SKIP] {clip_name} already exists.")
        continue

    wf = json.loads(json.dumps(BASE_WF))
    wf[POS_ID]["inputs"]["text"] = prompt_txt
    wf[LOAD_ID]["inputs"]["image"] = REF_COMFY_NAMES[ref_file]
    wf[LATENT_ID]["inputs"]["length"] = num_frames
    wf[SAMPLER_ID]["inputs"]["seed"] = random.randint(1, 2**31 - 1)

    for attempt in range(1, 4):
        try:
            print(f"[{idx}/100] Rendering {clip_name} ({num_frames}f, ref: {ref_file}) [Try {attempt}/3]...")
            pid = queue_prompt(wf)
            res = wait_for_job(pid)
            outputs = res.get("outputs", {})
            out_node = outputs.get(SAVE_ID) or next((v for v in outputs.values() if any(k in v for k in ("videos", "gifs", "images"))), None)
            if not out_node:
                raise RuntimeError(f"Empty outputs from ComfyUI (status: {res.get('status')})")
            vlist = out_node.get("videos") or out_node.get("gifs") or out_node.get("images")
            download_output_file(vlist[0], out_path)
            print(f"[{idx}/100] Saved -> {out_path}")
            break
        except Exception as e:
            print(f"  [Attempt {attempt}/3] Retrying after error: {e}")
            free_comfy_vram()
            time.sleep(5)
    else:
        print(f"  [FAILED] Skipping {clip_name} after 3 attempts.")

print("\nALL 100 CLIPS COMPLETE! Run build_100clip_cinema.py next to assemble your final movie.")
