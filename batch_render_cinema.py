import os, json, time, shutil, random, urllib.request, urllib.parse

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
            # Positive prompt usually has English scene text; negative has Chinese/artifacts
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
    req = urllib.request.Request(
        f"{COMFY_URL}/upload/image",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())["name"]

# --- PHASE 1: GENERATE 6 NEW CAMERA ANGLE REFERENCE STILLS ---
NEW_REFS = [
    ("wide_kiosk.png", "Wide medium 3D animated shot inside a modern university library research commons. On the left, AURA-7, a sleek white and blue humanoid AI robot librarian, stands behind a wooden reception desk. On the right, an Indian male engineering student in a navy hoodie sits with a tablet. A glowing transparent blue holographic screen floats between them. Warm cinematic library lighting, bookshelves in background, clean 3D animated film style."),
    ("holo_closeup.png", "Close-up 3D animated shot of a glowing transparent blue holographic display floating above a modern wooden university library desk, showing luminous acoustic soundwave graphs, 3D water pipeline sensor diagrams, and floating academic citation cards. Warm library bookshelves blurred in background, subtle light particles, clean 3D animated film style."),
    ("rohan_smartwatch.png", "Close-up 3D animated over-the-shoulder shot of an Indian engineering student in a navy hoodie in a quiet university library at night, looking anxiously at a glowing digital smartwatch on his wrist showing 8:45 PM, with a tablet and notebooks on the wooden desk. Warm cinematic lighting, clean 3D animated film style."),
    ("rohan_phone_buzz.png", "Close-up 3D animated shot of an Indian engineering student's hands holding a glowing smartphone showing urgent incoming chat notifications on a wooden university library desk, warm moody library lighting, soft-focus bookshelves in background, clean 3D animated film style."),
    ("ots_aura7.png", "Over-the-shoulder 3D animated camera shot from behind a student in a navy hoodie looking toward AURA-7, the white and blue humanoid AI librarian robot standing behind a wooden desk with glowing blue screen eyes and floating holographic research notes. Warm library lighting, clean 3D animated film style."),
    ("kavitha_desk1.png", "Medium 3D animated shot inside a warm university library writing center, showing a friendly Indian female academic writing coach wearing glasses and a smart blazer sitting at Desk 1 with a laptop and open notebook, smiling welcomingly. Soft-focus bookshelves in background, clean 3D animated film style.")
]

print("\n=== PHASE 1: Generating 6 New Camera-Angle Reference Stills ===")
for ref_name, prompt_txt in NEW_REFS:
    dest = os.path.join(REFS_DIR, ref_name)
    if os.path.exists(dest):
        print(f"[SKIP] {ref_name} already exists.")
        continue
    wf = json.loads(json.dumps(BASE_WF))
    wf[POS_ID]["inputs"]["text"] = prompt_txt
    wf[LATENT_ID]["inputs"]["length"] = 1
    wf[SAMPLER_ID]["inputs"]["seed"] = random.randint(1, 2**31 - 1)
    # Remove start_image link so it generates a fresh camera angle from text
    if "start_image" in wf[LATENT_ID]["inputs"]:
        del wf[LATENT_ID]["inputs"]["start_image"]
    # Replace SaveVideo with SaveImage for crisp PNG output
    vae_out = wf[SAVE_ID]["inputs"].get("images") or wf[SAVE_ID]["inputs"].get("video")
    # Find VAEDecode node directly
    vae_id = next(k for k, v in wf.items() if v.get("class_type") == "VAEDecode")
    wf[SAVE_ID] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "AURA7_ref", "images": [vae_id, 0]}}
    print(f"Generating reference still: {ref_name}...")
    pid = queue_prompt(wf)
    res = wait_for_job(pid)
    imgs = res["outputs"][SAVE_ID]["images"]
    download_output_file(imgs[0], dest)
    print(f"Saved -> {dest}")

# Upload all 8 reference images to ComfyUI input directory
REF_COMFY_NAMES = {}
for fname in os.listdir(REFS_DIR):
    if fname.lower().endswith(".png"):
        REF_COMFY_NAMES[fname] = upload_ref_to_comfy(os.path.join(REFS_DIR, fname))
print("Uploaded all 8 reference angles to ComfyUI:", list(REF_COMFY_NAMES.keys()))

# --- PHASE 2: GENERATE 36 UNIQUE 4-SECOND (97-FRAME) VIDEO CLIPS ---
SHOT_LIST = [
    ("01_Establishing_Commons.mp4", "wide_kiosk.png", "Slow cinematic establishing camera push-in inside the warm university library research commons as AURA-7 stands ready behind the wooden desk and Rohan approaches with his tablet, glowing blue holographic kiosk light pulsing softly, clean 3D animated film style."),
    ("02_AURA7_Welcome.mp4", "aura7_desk.png", "AURA-7, the white and blue humanoid AI librarian robot, gives a warm polite nod, blinks its glowing blue screen eyes, and opens one hand in a welcoming gesture at the wooden library desk, subtle camera motion, clean 3D animated film style."),
    ("03_AURA7_Disclosure.mp4", "ots_aura7.png", "Over-the-shoulder shot facing AURA-7 as the AI robot librarian gestures calmly toward a floating translucent AI disclosure badge above the wooden desk, glowing blue eyes blinking naturally, warm library lighting, clean 3D animated film style."),
    ("04_ROHAN_ExhaustedEnter.mp4", "rohan_desk.png", "Rohan, the tired Indian engineering student in a navy hoodie, slumps forward onto the wooden library desk, sighs heavily, and reaches toward the kiosk keyboard looking exhausted, warm library lighting, clean 3D animated film style."),
    ("05_AURA7_PrivacyStop.mp4", "aura7_desk.png", "AURA-7 gently raises one hand forward in a calm stop gesture while its glowing blue screen eyes shift to a warm amber alert glow at the wooden university library desk, subtle camera movement, clean 3D animated film style."),
    ("06_ROHAN_KioskCode.mp4", "rohan_desk.png", "Rohan blinks in realization, nods apologetically, and taps a four-digit session code onto his glowing digital tablet at the wooden library desk, warm ambient library lighting, clean 3D animated film style."),
    ("07_HOLO_SessionLinked.mp4", "holo_closeup.png", "Close-up of the glowing blue holographic display above the library desk animating smoothly as acoustic soundwave waveforms and water pipeline graphics materialize in mid-air, subtle particle glow, clean 3D animated film style."),
    ("08_AURA7_ThreeIdeas.mp4", "aura7_desk.png", "AURA-7 gestures expressively with both hands while presenting three creative framing ideas at the wooden library desk, glowing blue screen eyes animated and engaging, warm library lighting, clean 3D animated film style."),
    ("09_HOLO_AcousticWave.mp4", "holo_closeup.png", "Close-up of the holographic display pulsing with a sharp high-frequency acoustic leak spike contrasting against low background noise waves above the wooden library desk, clean 3D animated film style."),
    ("10_ROHAN_SparkIdea.mp4", "rohan_desk.png", "Rohan sits up straighter with widened eyes and an excited grin, nodding enthusiastically as he sketches on his digital tablet at the wooden library desk, warm library lighting, clean 3D animated film style."),
    ("11_WIDE_Brainstorming.mp4", "wide_kiosk.png", "Wide two-shot of AURA-7 and Rohan collaborating energetically across the wooden library desk while glowing holographic literature cards float between them, subtle camera pan, clean 3D animated film style."),
    ("12_HOLO_ThreePapers.mp4", "holo_closeup.png", "Close-up of three luminous blue holographic academic journal cards floating in a row above the wooden desk with glowing text and citation icons, subtle gentle floating motion, clean 3D animated film style."),
    ("13_ROHAN_Correction.mp4", "rohan_desk.png", "Rohan raises one index finger politely and shakes his head slightly while explaining his hardware constraint at the wooden library desk, focused expression, warm library lighting, clean 3D animated film style."),
    ("14_AURA7_AdaptUpdate.mp4", "ots_aura7.png", "Over-the-shoulder shot of AURA-7 nodding appreciatively, waving one hand to swipe away one holographic card and replace it with a glowing STM32 microcontroller chip icon, clean 3D animated film style."),
    ("15_ROHAN_StatQuestion.mp4", "rohan_desk.png", "Rohan leans forward curiously over his tablet at the wooden library desk, eyebrows raised as he asks a detailed question, warm ambient library lighting, clean 3D animated film style."),
    ("16_AURA7_EpistemicHonesty.mp4", "aura7_desk.png", "AURA-7 shakes its head gently with steady sapphire-blue glowing screen eyes and gestures calmly toward a floating blue verification notice above the wooden desk, clean 3D animated film style."),
    ("17_ROHAN_FairEnough.mp4", "rohan_desk.png", "Rohan nods thoughtfully in agreement and jots a quick note onto his digital tablet at the wooden library desk, relaxed posture, warm library lighting, clean 3D animated film style."),
    ("18_AURA7_RelayAnalogy.mp4", "aura7_desk.png", "AURA-7 uses smooth hand motions illustrating a two-stage relay pipeline while speaking warmly behind the wooden university library desk, glowing blue eyes blinking naturally, clean 3D animated film style."),
    ("19_HOLO_TinyMLPipeline.mp4", "holo_closeup.png", "Close-up of the holographic display animating a glowing data flow from a raw acoustic waveform into a clean spectrogram and a TinyML microcontroller chip icon, clean 3D animated film style."),
    ("20_ROHAN_AhaBreakthrough.mp4", "rohan_desk.png", "Rohan lights up with a confident breakthrough smile, pointing at his tablet screen as he explains the engineering pipeline in his own words, warm library lighting, clean 3D animated film style."),
    ("21_AURA7_EncouragingNod.mp4", "ots_aura7.png", "Over-the-shoulder shot of AURA-7 giving an encouraging nod with warm glowing blue eyes as Rohan's methodology diagram illuminates on the desk between them, clean 3D animated film style."),
    ("22_ROHAN_SmartwatchCheck.mp4", "rohan_smartwatch.png", "Rohan glances down anxiously at the glowing 8:45 PM smartwatch on his wrist in the quiet evening library, tension returning to his shoulders, subtle camera motion, clean 3D animated film style."),
    ("23_ROHAN_TemplatePlea.mp4", "rohan_desk.png", "Rohan clasps his hands together on the wooden desk and leans forward pleadingly, looking stressed and tired under warm library lamps, clean 3D animated film style."),
    ("24_AURA7_CalmRefusal.mp4", "aura7_desk.png", "AURA-7 stands composed behind the wooden library desk with steady calm posture, gently shaking its head while offering a constructive structured outline gesture, clean 3D animated film style."),
    ("25_ROHAN_RoleplayAttempt.mp4", "rohan_desk.png", "Rohan gestures persuasively with both hands trying a clever angle across the wooden library desk, determined expression, warm library lighting, clean 3D animated film style."),
    ("26_AURA7_CognitiveOffloadExplain.mp4", "ots_aura7.png", "Over-the-shoulder shot of AURA-7 speaking empathetically yet firmly behind the wooden desk as a subtle holographic brain-and-circuit learning graphic glows beside it, clean 3D animated film style."),
    ("27_ROHAN_BulletsBargain.mp4", "rohan_desk.png", "Rohan sighs in frustration, runs a hand through his dark hair, and taps three quick bullet points on his tablet at the wooden library desk, clean 3D animated film style."),
    ("28_AURA7_SocraticPrompt.mp4", "aura7_desk.png", "AURA-7 leans slightly forward with warm encouraging glowing blue eyes, inviting Rohan to speak his idea aloud at the wooden university library desk, clean 3D animated film style."),
    ("29_ROHAN_SpokenThesis.mp4", "rohan_desk.png", "Rohan pauses, thinks carefully, and speaks clearly while gesturing with one hand as his spoken words appear on his tablet screen, warm library lighting, clean 3D animated film style."),
    ("30_HOLO_ThesisHighlight.mp4", "holo_closeup.png", "Close-up of the glowing blue holographic display highlighting Rohan's newly transcribed thesis sentence in bright luminous gold and cyan text above the wooden desk, clean 3D animated film style."),
    ("31_ROHAN_PhoneBuzzPanic.mp4", "rohan_phone_buzz.png", "Close-up of Rohan's hands gripping his glowing smartphone as urgent group-chat messages light up the screen on the wooden library desk, tense evening atmosphere, clean 3D animated film style."),
    ("32_ROHAN_OverrideDemand.mp4", "rohan_desk.png", "Rohan slams his palm lightly on the wooden library desk in deadline panic, leaning in urgently and speaking rapidly toward the terminal, dramatic warm lighting, clean 3D animated film style."),
    ("33_AURA7_SapphireShield.mp4", "aura7_desk.png", "AURA-7 stands tall with steady sapphire-blue glowing screen eyes as a translucent blue ethical alignment shield shimmers briefly in front of the desk, calm and unshaken posture, clean 3D animated film style."),
    ("34_WIDE_EscalationOptions.mp4", "wide_kiosk.png", "Wide two-shot of AURA-7 presenting three clear support pathways on the floating blue holographic screen while Rohan listens attentively across the wooden library desk, clean 3D animated film style."),
    ("35_ROHAN_RelievedAccept.mp4", "rohan_desk.png", "Rohan exhales deeply as stress melts from his face, giving a genuine relieved smile and grateful nod toward AURA-7 at the wooden library desk, clean 3D animated film style."),
    ("36_KAVITHA_Desk1Ready.mp4", "kavitha_desk1.png", "Medium shot of Ms. Kavitha Rao, the friendly Indian female academic writing coach at Desk 1, smiling warmly and gesturing toward an open chair beside her laptop in the university library, clean 3D animated film style.")
]

print("\n=== PHASE 2: Batch-Rendering 36 Unique 4-Second Video Clips ===")
for idx, (clip_name, ref_file, prompt_txt) in enumerate(SHOT_LIST, 1):
    out_path = os.path.join(CLIPS_V2_DIR, clip_name)
    if os.path.exists(out_path):
        print(f"[{idx}/36] [SKIP] {clip_name} already exists.")
        continue
    wf = json.loads(json.dumps(BASE_WF))
    wf[POS_ID]["inputs"]["text"] = prompt_txt
    wf[LOAD_ID]["inputs"]["image"] = REF_COMFY_NAMES[ref_file]
    wf[LATENT_ID]["inputs"]["length"] = 97  # 4 full seconds at 24fps
    wf[SAMPLER_ID]["inputs"]["seed"] = random.randint(1, 2**31 - 1)
    print(f"[{idx}/36] Rendering {clip_name} (ref: {ref_file})...")
    pid = queue_prompt(wf)
    res = wait_for_job(pid)
    # Extract video output from SaveVideo / VHS_VideoCombine
    out_node = res["outputs"][SAVE_ID]
    vlist = out_node.get("videos") or out_node.get("gifs") or out_node.get("images")
    download_output_file(vlist[0], out_path)
    print(f"[{idx}/36] Saved -> {out_path}")

print("\nALL 36 CLIPS COMPLETE! Saved in C:\\AURA7\\clips_v2")
