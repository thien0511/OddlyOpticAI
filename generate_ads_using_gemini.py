# veo3_viral_ad.py
# Goal: Turn a detailed scene prompt into a short, viral-potential ad using Veo 3 on Vertex AI.
# Notes:
# - Keep a strong hook (0-2s), payoff (2-6s), and CTA (6-8s).
# - Preview model supports 16:9 only and 8 seconds total duration (24fps).
# - Audio generation is supported; include dialogue and sound direction in the prompt.
# Docs:
#   Veo 3 preview model + capabilities: https://cloud.google.com/... (model id veo-3.0-generate-preview)
#   Veo prompt guide (style/camera/composition): cloud.google.com/.../video-gen-prompt-guide
#   Google Gen AI SDK (Vertex mode): googleapis.github.io/python-genai/

import time
import json
from google import genai
from google.genai import types
from google.oauth2 import service_account
from google.cloud import secretmanager

# ---------- Config ----------
GCP_PROJECT = "test-thien-nguyen-h3e79r"     # <- change
VERTEX_LOCATION = "us-central1"         # Veo 3 preview is available here
SECRET_ID = "gcp-credentials"           # <- your Secret Manager secret name

# Paste your scene prompt here (can be any “viral-potential ad” concept)
USER_PROMPT = """A GoPro POV selfie vlog shot at arm’s length, wide-angle, capturing Shiva and Milo...
Dialogue: "These idols are almost ready. Every brushstroke holds faith. Bappa comes from the earth..."
""".strip()

# ---------- Helpers ----------
def get_sa_credentials_from_secret_manager(project_id: str, secret_id: str):
    """Read SA JSON from Secret Manager and build google.oauth2 Credentials in-memory."""
    client = secretmanager.SecretManagerServiceClient()
    name = client.secret_version_path(project_id, secret_id, "latest")
    payload = client.access_secret_version(request={"name": name}).payload.data.decode("utf-8")
    info = json.loads(payload)
    creds = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    return creds

# ---------- Utilities ----------

def fix_smart_quotes(s: str) -> str:
    """Fix common mojibake for quotes/apostrophes pasted from rich text."""
    if not s:
        return s
    replacements = {
        "â€™": "'", "â€œ": '"', "â€\x9d": '"', "â€": '"', "â€˜": "'",
        "’": "'", "“": '"', "”": '"', "′": "'", "–": "-", "—": "-"
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    return s.strip()

def craft_viral_prompt(user_scene: str) -> str:
    """Wrap user scene with a structure that enforces hook, payoff, CTA and ad grammar."""
    user_scene = fix_smart_quotes(user_scene)

    template = f"""
[CONTEXT]
You are directing a short, cinematic advertisement designed for virality. Keep high motion, clear visual grammar, and audible, well-mixed sound.

[GOAL]
Maximize retention and shareability. Deliver product value emotionally, not as a generic list of features.

[STRUCTURE: 8s @ 24fps, 16:9]
0–2s HOOK: Pattern-interrupt visual & sonic hit. Immediate POV or bold motion. On-screen text ≤ 7 words.
2–6s PAYOFF: Show the product/value in action with concrete, sensory details from the scene. Camera motion is purposeful. Maintain beat changes every ~1s.
6–8s CTA: Clear, spoken and on-screen. End on logo/packshot/single strong frame.

[SCENE DETAILS]
{user_scene}

[STYLE & CAMERA]
Cinematic realism; dynamic POV; motivated camera pans; tactile Foley; earthy tones and saffron accents (if present in scene); avoid flat lighting; micro-contrasts and dust motes in god rays; keep motion continuity and foreground parallax.

[TEXT & CAPTION]
Large, bold, high-contrast title-safe captions. Keep to ≤ 2 lines at a time.

[AUDIO]
Generate clean dialogue, subtle ambient bed, tasteful whooshes on cuts. Balance for speech intelligibility.

[SAFETY]
Respect cultural/religious context; no harmful or disrespectful depictions.

[OUTPUT]
Render 8 seconds, 24 fps, 16:9. Include native audio.
"""
    return "\n".join(line.strip() for line in template.splitlines() if line.strip())

def negative_prompt() -> str:
    """Things to avoid to prevent a generic ad look."""
    return (
        "banal corporate stock footage; flat lighting; static tripod shots; "
        "bland elevator music; long expository text; generic transitions; "
        "slow start; no hook; no CTA; low motion; incoherent sound mix"
    )

# ---------- Veo 3 call on Vertex AI ----------

def generate_veo3_video(prompt_text: str, out_file: str = "veo3_ad.mp4"):
    """
    Generate an 8s video with audio using Veo 3 (Vertex AI).
    Requires env vars: GOOGLE_GENAI_USE_VERTEXAI=true, GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION.
    """
    creds = get_sa_credentials_from_secret_manager(GCP_PROJECT, SECRET_ID)

    client = genai.Client(
        vertexai=True,
        project=GCP_PROJECT,
        location=VERTEX_LOCATION,
        credentials=creds,
    )

    # Build final prompt
    final_prompt = craft_viral_prompt(prompt_text)

    # Create long-running operation
    op = client.models.generate_videos(
        model="veo-3.0-generate-preview",  # Veo 3 preview (Vertex)
        prompt=final_prompt,
        config=types.GenerateVideosConfig(
            number_of_videos=1,
            fps=24,
            duration_seconds=8,         # Veo 3 preview is 8s
            aspect_ratio="16:9",        # 16:9 supported in preview
            generate_audio=True,        # natively generate audio
            enhance_prompt=True,        # let Gemini refine phrasing for the model
            negative_prompt=negative_prompt(),  # steer away from generic look
        ),
    )

    # Poll until done
    while not op.done:
        time.sleep(10)
        op = client.operations.get(op)

    video = op.result.generated_videos[0].video  # google.genai.types.Video
    video.save(out_file)  # SDK helper to save MP4
    return out_file, op.name  # operation name for traceability

# ---------- Example run ----------

if __name__ == "__main__":
    USER_PROMPT = """
{
  "composition": {
    "width": 1920,
    "height": 1080,
    "fps": 30,
    "duration": 1.50,
    "background": "transparent"
  },
  "assets": {
    "video": {
      "id": "bgVideo",
      "type": "video",
      "prompt": "A serene nature scene: a wide meadow with tall golden grass swaying gently in the breeze, soft morning sunlight streaming through, with distant green hills on the horizon. Camera locked, cinematic composition, natural colors, peaceful atmosphere.",
      "playback": {
        "startAt": 0.00,
        "speed": 1.0,
        "loop": false
      },
      "transform": {
        "fit": "cover",
        "position": {
          "x": 960,
          "y": 540
        },
        "scale": 1.0,
        "rotation": 0
      },
      "audio": {
        "volume": 0
      }
    },
    "solids": [
      {
        "id": "whiteSolid",
        "type": "solid",
        "color": "#FFFFFF",
        "alpha": 1.0
      }
    ]
  },
  "video": {
    "layerId": "videoLayer",
    "assetId": "bgVideo",
    "start": 0.00,
    "end": 1.50,
    "zIndex": 0,
    "effects": []
  },
  "transition": {
    "name": "GridShutterReveal",
    "type": "proceduralGrid",
    "overlayAssetId": "whiteSolid",
    "rows": 4,
    "cols": 6,
    "tileSpacing": 0,
    "edgeSoftness": 0.0,
    "dropShadow": {
      "enabled": true,
      "color": "#000000",
      "opacity": 0.12,
      "blur": 12,
      "offsetX": 0,
      "offsetY": 6
    },
    "animation": {
      "mode": "slide_out_from_center",
      "duration": 1.00,
      "easing": "easeInOutCubic",
      "motionBlur": {
        "enabled": true,
        "amount": 0.35
      },
      "stagger": {
        "type": "byDistanceFromCenter",
        "maxDelay": 0.12
      },
      "outDistance": "to_frame_edge"
    },
    "layer": {
      "id": "gridLayer",
      "start": 0.00,
      "end": 1.00,
      "zIndex": 1
    },
    "seed": 8742
  },
}
""".strip()

    path, op_id = generate_veo3_video(USER_PROMPT, out_file="viral_potential_ad_5.mp4")
    print(f"✅ Saved video to: {path}")
    print(f"Operation: {op_id}")
