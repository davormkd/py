import json
import os
import re
import subprocess
import sys
import threading
import time
import requests

WIN_PATH = sys.argv[1] if len(sys.argv) > 1 else "."

try:
  target_path = subprocess.check_output(
      ["wslpath", "-u", WIN_PATH], text=True
  ).strip()
except Exception:
  target_path = WIN_PATH

if os.path.exists(target_path):
  os.chdir(target_path)

def glitter_intro(duration=1.6):
  sparks = ["✦", "✧", "✶", "✷", "✺", "·", " "]
  colors = [
      "\033[96m",  # helles Cyan
      "\033[95m",  # helles Magenta
      "\033[93m",  # helles Gelb
      "\033[94m",  # helles Blau
      "\033[92m",  # helles Grün
  ]
  reset = "\033[0m"
  width = 41
  end_time = time.time() + duration

  while time.time() < end_time:
    # Laufendes Glitzern + farbige Funken über die Bannerbreite
    pos = int((time.time() * 25) % width)
    chars = []
    for i in range(width):
      if i == pos:
        chars.append(f"\033[97m✦{reset}")
      elif random.random() < 0.28:
        chars.append(f"{random.choice(colors)}{random.choice(sparks)}{reset}")
      else:
        chars.append(" ")
    sys.stdout.write("\r" + "".join(chars))
    sys.stdout.flush()
    time.sleep(0.07)

  sys.stdout.write("\r" + " " * (width + 10) + "\r")
  sys.stdout.flush()


print("=========================================")
print("  LOKALER KI-AGENT (NATIV)")
print(f"  Arbeitsverzeichnis: {os.getcwd()}")
print("=========================================")

try:
  res = requests.get("http://localhost:11434/api/tags", timeout=10).json()
  models = [m["name"] for m in res.get("models", [])]
except Exception as e:
  print(f"Fehler: Ollama nicht erreichbar ({e})")
  sys.exit(1)

print("\nVerfügbare Modelle:")
for idx, model in enumerate(models, 1):
  print(f"  [{idx}] {model}")

choice = input("\nWelches Modell nutzen? (Nummer): ").strip()
try:
  selected_model = models[int(choice) - 1]
except Exception:
  selected_model = models[0] if models else "qwen2.5:14b"

print(f"Ausgewählt: {selected_model}")
print("Tippe 'exit' zum Beenden.\n" + "-" * 41)

system_prompt = (
    "Du bist ein hilfreicher KI-Assistent und Systemagent. "
    "Wenn der Nutzer dich bittet, eine Datei zu erstellen, zu lesen, zu "
    "ändern oder Befehle auszuführen, "
    "antworte ausschließlich mit einem gültigen JSON-Objekt in dieser Form:\n"
    '{"action": "bash", "command": "DEIN_SHELL_BEFEHL"}\n'
    "Wenn es eine normale Frage oder Erklärung ist, antworte mit normalem"
    " Text ohne JSON."
)

history = [{"role": "system", "content": system_prompt}]


def extract_bash_command(text: str):
  cleaned = text.strip()
  # Falls das Modell ```json ... ``` nutzt
  fenced = re.search(
      r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL
  )
  candidates = [fenced.group(1)] if fenced else []

  # Direktes JSON oder eingebettetes JSON-Objekt suchen
  candidates.append(cleaned)
  brace_match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
  if brace_match:
    candidates.append(brace_match.group(0))

  for cand in candidates:
    try:
      data = json.loads(cand)
      if (
          isinstance(data, dict)
          and data.get("action") == "bash"
          and data.get("command")
      ):
        return data["command"]
    except Exception:
      continue
  return None


while True:
  user_input = input("\n> ").strip()
  if not user_input or user_input.lower() == "exit":
    break

  history.append({"role": "user", "content": user_input})

  payload = {"model": selected_model, "messages": history, "stream": True}

  stop_spinner = threading.Event()
  start_time = time.time()
  first_token_seen = False
  full_reply = []

  def spinner():
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    i = 0
    while not stop_spinner.is_set():
      elapsed = time.time() - start_time
      sys.stdout.write(
          f"\r{frames[i % len(frames)]} Modell denkt & arbeitet..."
          f" ({elapsed:.1f}s)"
      )
      sys.stdout.flush()
      i += 1
      time.sleep(0.1)
    sys.stdout.write("\r" + " " * 55 + "\r")
    sys.stdout.flush()

  spin_thread = threading.Thread(target=spinner, daemon=True)
  spin_thread.start()

  try:
    with requests.post(
        "http://localhost:11434/api/chat",
        json=payload,
        stream=True,
        timeout=300,
    ) as resp:
      resp.raise_for_status()
      for line in resp.iter_lines(decode_unicode=True):
        if not line:
          continue
        chunk = json.loads(line)
        msg = chunk.get("message", {})
        token = msg.get("content", "")

        if token and not first_token_seen:
          first_token_seen = True
          stop_spinner.set()
          spin_thread.join(timeout=0.5)
          print()  # saubere Zeile nach Spinner

        if token:
          full_reply.append(token)
          # Nur live ausgeben, wenn es nicht nach JSON aussieht
          joined_so_far = "".join(full_reply).lstrip()
          if not joined_so_far.startswith("{") and not joined_so_far.startswith(
              "```"
          ):
            print(token, end="", flush=True)

        if chunk.get("done"):
          break

    stop_spinner.set()
    spin_thread.join(timeout=0.5)

    bot_msg = "".join(full_reply)
    history.append({"role": "assistant", "content": bot_msg})

    cmd = extract_bash_command(bot_msg)
    if cmd:
      print(f"\n[Arbeite / Ausführen]: {cmd}", flush=True)
      cmd_res = subprocess.run(
          cmd, shell=True, capture_output=True, text=True
      )
      output = cmd_res.stdout if cmd_res.stdout else cmd_res.stderr
      print(f"[Ergebnis]:\n{output}", flush=True)
      history.append(
          {"role": "user", "content": f"Befehlsausgabe:\n{output}"}
      )
    else:
      print()  # Zeilenumbruch am Ende des Streams

  except Exception as e:
    stop_spinner.set()
    spin_thread.join(timeout=0.5)
    print(f"\nFehler bei der Kommunikation mit Ollama: {e}", flush=True)
