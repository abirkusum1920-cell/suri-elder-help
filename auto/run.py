"""রোজের অটো পোস্ট।  python run.py photo|reel  [--dry]
--dry = শুধু বানিয়ে out/ ফোল্ডারে রাখে, পোস্ট করে না।"""
import base64
import datetime
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import requests

import draw
from stories import STORIES

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
STATE = HERE / "state.json"
SITE = "https://abirkusum1920-cell.github.io/suri-elder-help/"
PHONE = "9832899309"
PAGE_NAME = "Suri Elder Help"
GRAPH = "https://graph.facebook.com/v21.0"
VOICE = "Charon"
TARGET = {"photo": (9, 0), "reel": (19, 0)}   # ভারতের সময়
ALL_LINE = ("শুধু এই একটা কাজ নয়। বাজার, ওষুধ, খাবার জল, বিল জমা, ডাক্তার দেখাতে সঙ্গে যাওয়া, "
            "বা ঘরের অন্য যেকোনো দরকারি কাজে সিউড়ি এল্ডার হেল্পকে ডাকতে পারেন।")
END_LINE = ("ফোন নম্বর আর লিংক বায়োতে দেওয়া আছে। "
            "বিষয়টি কিন্তু অতি গুরুত্বপূর্ণ। তাই আপনার প্রতিবেশী ও আত্মীয়-স্বজন সকলকে জানিয়ে দিন। "
            "শেয়ার করুন। আর সঙ্গে থাকতে ফলো করুন। "
            "সিউড়ি এল্ডার হেল্প। কর্ণধার, পার্থসারথি দাস।")


def now_ist():
    return datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)


def story(kind):
    n = now_ist().date().toordinal()
    return STORIES[(n + (3 if kind == "photo" else 0)) % len(STORIES)]


def caption(kind, title, service):
    head = f"{title}\n\n{service}\nকাজ শুরুর আগে খরচ জানিয়ে দেওয়া হয়।"
    tail = (f"ফোন করুন: {PHONE}\nঅনলাইনে জানান: {SITE}\n\n"
            "Suri Elder Help, সিউড়ি\nকর্ণধার: পার্থসারথি দাস\n\n#সিউড়ি #বীরভূম #SuriElderHelp")
    if kind == "reel":
        head = f"{title}\nফোন নম্বর ও লিংক বায়োতে দেওয়া আছে।\n\n{service}"
    every = "বাজার, ওষুধ, খাবার জল, বিল জমা, ডাক্তার দেখাতে সঙ্গে যাওয়া বা অন্য যেকোনো দরকারি কাজে ডাকুন।"
    return f"{head}\n\n{every}\n\n{tail}"


def run(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(path)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def speak(text, path):
    """Gemini Charon কণ্ঠ।"""
    key = os.environ["GEMINI_API_KEY"].strip()
    style = ("Read this Bengali text aloud in natural West Bengal Bengali, as a warm, calm male storyteller. "
             "Read every word. Pause about one second between paragraphs:\n\n")
    body = {"contents": [{"role": "user", "parts": [{"text": style + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    last = ""
    for model in ("gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts", "gemini-2.5-flash-tts"):
        for attempt in range(3):
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              headers={"x-goog-api-key": key}, json=body, timeout=180)
            if r.status_code == 200:
                parts = ((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or []
                data = next((p["inlineData"] for p in parts if "inlineData" in p), None)
                if data:
                    rate = re.search(r"rate=(\d+)", data.get("mimeType", ""))
                    pcm = path.with_suffix(".pcm")
                    pcm.write_bytes(base64.b64decode(data["data"]))
                    run("-f", "s16le", "-ar", rate.group(1) if rate else 24000, "-ac", 1, "-i", pcm, path)
                    return
                last = f"{model}: শব্দ আসেনি"
            else:
                last = f"{model}: HTTP {r.status_code} {r.text[:200]}"
                if r.status_code not in (429, 500, 503):
                    break
            time.sleep(25 * (attempt + 1))
    raise RuntimeError("কণ্ঠ তৈরি হলো না — " + last)


def cut_points(audio, texts):
    """কথার ফাঁক খুঁজে কোন দৃশ্য কতক্ষণ থাকবে।"""
    total = duration(audio)
    p = subprocess.run(["ffmpeg", "-i", str(audio), "-af", "silencedetect=noise=-38dB:d=0.3", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", p.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", p.stderr)]
    gaps = [((a + b) / 2, b - a) for a, b in zip(starts, ends)]
    cuts, acc, size = [0.0], 0, sum(map(len, texts))
    for t in texts[:-1]:
        acc += len(t)
        want = total * acc / size
        near = [(abs(m - want) - length * 3, m) for m, length in gaps
                if abs(m - want) < total * .1 and m > cuts[-1] + 1]
        cuts.append(min(near)[1] if near else max(want, cuts[-1] + 1))
    return cuts + [total]


def make_reel(scenes, silent=False):
    OUT.mkdir(exist_ok=True)
    texts = [c for _, c in scenes] + [ALL_LINE, END_LINE]
    voice = OUT / "voice.wav"
    if silent:  # পরীক্ষার জন্য, কণ্ঠ ছাড়া
        run("-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", sum(map(len, texts)) / 13, voice)
    else:
        speak("\n\n".join(texts), voice)
        if not 8 <= len(" ".join(texts)) / duration(voice) <= 19:
            raise RuntimeError("কণ্ঠে কথা বাদ পড়েছে মনে হচ্ছে — পরের বার আবার চেষ্টা হবে")
    cuts = cut_points(voice, texts)
    cuts[-1] += 1.5  # শেষ পর্দা একটু বেশি থাকবে
    clips = []
    for i in range(len(texts)):
        img, clip = OUT / f"s{i}.png", OUT / f"c{i}.mp4"
        if i < len(scenes):
            draw.scene(scenes[i][0], scenes[i][1], img)
        elif i == len(scenes):
            draw.services_card(img)
        else:
            draw.end_card(img)
        sec = cuts[i + 1] - cuts[i]
        frames = round(sec * 30)
        run("-loop", 1, "-i", img, "-vf",
            f"scale=2160:3840,zoompan=z='1+0.04*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d=1:s=1080x1920:fps=30,fade=t=in:d=0.3", "-framerate", 30, "-frames:v", frames,
            "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", clip)
        clips.append(clip)
    (OUT / "list.txt").write_text("".join(f"file '{c.name}'\n" for c in clips))
    total = cuts[-1]
    video = OUT / "reel.mp4"
    # কণ্ঠের নিচে খুব হালকা নরম সুর (নিজেদের তৈরি, তাই কপিরাইট নেই)
    pad = "0.5*sin(2*PI*220*t)+0.35*sin(2*PI*277.18*t)+0.3*sin(2*PI*329.63*t)"
    run("-f", "concat", "-safe", 0, "-i", OUT / "list.txt", "-i", voice,
        "-f", "lavfi", "-i", f"aevalsrc='{pad}':s=44100:d={total}",
        "-filter_complex",
        f"[1:a]apad,atrim=0:{total}[v];[2:a]volume=0.035,tremolo=f=0.15:d=0.5,"
        f"afade=t=in:d=2,afade=t=out:st={total - 2}:d=2[m];[v][m]amix=inputs=2:normalize=0[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", 44100, "-t", total, video)
    return video


def ok(r, what):
    j = r.json()
    if r.status_code >= 300 or j.get("error"):
        raise RuntimeError(f"{what} হলো না: {j.get('error', {}).get('message', r.text[:200])}")
    return j


def page():
    """(পেজ ID, পেজের চাবি)। নাম না মিললে কোথাও পোস্ট হয় না।"""
    raw = os.environ["FB_PAGE_TOKEN"].strip()
    j = requests.get(f"{GRAPH}/me/accounts", timeout=30,
                     params={"fields": "id,name,access_token", "limit": 100, "access_token": raw}).json()
    if j.get("data") is not None:
        for p in j["data"]:
            if p["name"].strip().lower() == PAGE_NAME.lower():
                return p["id"], p["access_token"]
        raise RuntimeError("চাবিতে Suri Elder Help পেজ নেই")
    me = ok(requests.get(f"{GRAPH}/me", timeout=30, params={"fields": "id,name", "access_token": raw}), "চাবি পরীক্ষা")
    if me["name"].strip().lower() != PAGE_NAME.lower():
        raise RuntimeError(f"ভুল পেজের চাবি: {me['name']}")
    return me["id"], raw


def post_photo(image, text):
    pid, tok = page()
    with open(image, "rb") as f:
        return ok(requests.post(f"{GRAPH}/{pid}/photos", timeout=300, data={"caption": text, "access_token": tok},
                                files={"source": f}), "ছবি পোস্ট")["id"]


def post_reel(video, text):
    pid, tok = page()
    start = ok(requests.post(f"{GRAPH}/{pid}/video_reels", timeout=60,
                             data={"upload_phase": "start", "access_token": tok}), "রিল শুরু")
    with open(video, "rb") as f:
        ok(requests.post(start["upload_url"], data=f, timeout=900, headers={
            "Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(video.stat().st_size)}), "রিল আপলোড")
    ok(requests.post(f"{GRAPH}/{pid}/video_reels", timeout=120, data={
        "upload_phase": "finish", "video_id": start["video_id"], "video_state": "PUBLISHED",
        "description": text, "access_token": tok}), "রিল প্রকাশ")
    return start["video_id"]


def main():
    kind, dry = sys.argv[1], "--dry" in sys.argv
    scheduled = os.environ.get("SCHEDULED") == "1"
    today = now_ist().date().isoformat()
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    if not dry:
        missing = [k for k in ("FB_PAGE_TOKEN",) + (("GEMINI_API_KEY",) if kind == "reel" else ())
                   if not os.environ.get(k, "").strip()]
        if missing:
            print("চাবি এখনো বসানো হয়নি:", ", ".join(missing))
            sys.exit(0 if scheduled else 1)
    if scheduled and state.get(kind) == today:
        print("আজকেরটা আগেই হয়ে গেছে")
        return
    h, m = TARGET[kind]
    target = now_ist().replace(hour=h, minute=m, second=0, microsecond=0)
    # GitHub কয়েক ঘণ্টা দেরিতেও ডাকে। সময়ের অনেক আগে ডাক এলে বসে থাকা নয় — পরের ডাকে হবে।
    if scheduled and (target - now_ist()).total_seconds() > 150 * 60:
        print("পোস্টের সময় এখনো অনেক দূরে — পরের ডাকে হবে")
        return
    OUT.mkdir(exist_ok=True)
    _, title, service, scenes = story(kind)
    text = caption(kind, title, service)
    if kind == "photo":
        media = OUT / "post.png"
        draw.post_image(story(kind)[0], title, service, media)
    else:
        media = make_reel(scenes, silent="--silent" in sys.argv)
    (OUT / "caption.txt").write_text(text, encoding="utf-8")
    if dry:
        print("তৈরি:", media)
        return
    if scheduled:  # সময়ের আগে ডাক পড়লে সময় পর্যন্ত অপেক্ষা
        wait = (target - now_ist()).total_seconds()
        if wait > 0:
            print(f"{int(wait / 60)} মিনিট অপেক্ষা")
            time.sleep(wait)
    pid = post_reel(media, text) if kind == "reel" else post_photo(media, text)
    # রাতে বা ভোরে হাতে চালালে সেদিনের নির্ধারিত পোস্ট যেন বাদ না যায়
    if scheduled or now_ist().hour >= {"photo": 6, "reel": 12}[kind]:
        state[kind] = today
        STATE.write_text(json.dumps(state))
    print("✅ পোস্ট হয়েছে:", pid)


if __name__ == "__main__":
    main()
