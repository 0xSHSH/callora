# Setup and usage

## How it works

- `adb` dials, hangs up and looks up contacts on the phone.
- A small program (`android/src/CallAudio.java`) runs on the phone with adb-shell permissions. It reports
  call state and uses Android's call audio interception API (Android 13+) to hear the other person and
  play the AI's voice into the call.
- On phones that don't allow that, the computer pairs with the phone as a Bluetooth hands-free kit
  instead, like a car (Windows and Linux).
- A speech-to-speech AI model does the talking: short turns, interruptions, keypad tones for phone menus,
  hanging up politely. Transcripts are saved on your computer.

## Voice providers

| Provider | Cost | Default model / voice | What you need |
|---|---|---|---|
| `gemini` (default) | **Free** on the Gemini API free tier (rate-limited); paid per minute if billing is on | `gemini-3.8-live` / Kore | Free API key from [Google AI Studio](https://aistudio.google.com/apikey), or a Vertex AI project |
| `openai` | Paid per minute of audio | `gpt-realtime-2.1` / marin | [OpenAI API key](https://platform.openai.com/api-keys) with billing |

`callora setup` asks which one to use; `--provider` overrides it per call. Other endpoints
that speak the OpenAI Realtime protocol (for example Azure OpenAI) work through
`CALLORA_OPENAI_URL`.

### More providers through Pipecat

[Pipecat](https://github.com/pipecat-ai/pipecat) (BSD-2) already talks to dozens of AI voice services, so
callora uses it for everything beyond Gemini and OpenAI. It is an optional extra (Python 3.11+).

| Provider | What talks | Install |
|---|---|---|
| `grok` | Grok Voice (xAI) speech-to-speech; key in `CALLORA_XAI_API_KEY` | `uv tool install ".[grok]"` |
| `pipeline` | Speech-to-text + LLM + text-to-speech that you choose | `[pipecat]` extra plus the services, see below |
| `local` | Whisper + Ollama + Kokoro on your computer: **free, nothing leaves it** | `[local]` extra, plus [Ollama](https://ollama.com) with `ollama pull llama3.2` |

`pipeline` services (pass `--stt/--llm/--tts`, or set `CALLORA_STT/LLM/TTS`; add `:model`, or
`:voice` for TTS):

| Part | Choices |
|---|---|
| `--stt` | `deepgram`, `elevenlabs`, `openai`, `groq`, `whisper` (local) |
| `--llm` | `openai`, `anthropic`, `google`, `vertex`, `groq`, `grok`, `openrouter`, `ollama` (local) |
| `--tts` | `elevenlabs`, `cartesia`, `openai`, `deepgram`, `kokoro` (local), `piper` (local) |

```
uv tool install ".[pipecat]" \
    --with "pipecat-ai[deepgram,anthropic,elevenlabs]"
callora call "Salon" --goal "..." --provider pipeline \
    --stt deepgram --llm anthropic:claude-haiku-4-5 --tts elevenlabs:<voice id>
```

API keys go in `~/.callora/.env` named after the service: `CALLORA_DEEPGRAM_API_KEY`,
`_ELEVENLABS_API_KEY`, `_ANTHROPIC_API_KEY`, `_GROQ_API_KEY`, `_CARTESIA_API_KEY`, `_OPENROUTER_API_KEY`,
`_XAI_API_KEY` (the plain names like `ELEVENLABS_API_KEY` work too). `callora check` says exactly
which package or key is missing.

**Speed:** speech-to-speech models (Gemini Live, OpenAI, Grok) answer in about a second. A pipeline adds
up the parts: in testing, local Whisper + Gemini 3.8 Flash + Kokoro took about 4-5 s from the caller
finishing to the AI speaking, most of it the LLM. Pick a fast LLM (Groq, a mini/flash/haiku model) for
pipelines. The `local` provider's speed depends on your computer.

**Free tier and privacy:** on Gemini's free tier, Google may use what is said on your calls (including the
other person's words) to improve its products. If that isn't acceptable, enable billing on the key
(paid tier) or use Vertex AI or OpenAI. The free tier's limits are shown in AI Studio for your key.

| Your phone | Audio mode | Computer |
|---|---|---|
| Passes `callora check` | `phone`: adb only | macOS, Windows, Linux |
| Fails the check | `bluetooth`: adb for control, Bluetooth for audio | Windows, Linux |

> **Status: early.** Tested so far: `phone` mode with a Samsung Galaxy M14 5G (Android 15) from macOS and
> Windows 11, over USB and wireless adb, in English and Telugu, with Gemini Live. The `openai` provider is
> tested against a simulated server only, not yet on a real call. Pipecat providers: `pipeline` tested in a
> simulated call (Whisper + Vertex Gemini + Kokoro); `grok`, `local` with Ollama, and the hosted
> STT/TTS services are untested so far. `bluetooth` mode is implemented and its
> audio code is tested, but it hasn't been used with a real phone yet. Reports from other phones are very
> welcome; run `callora check` and open an issue with the output.

## Manual setup (without an agent)

### Requirements

- An **Android 13+ phone** with a SIM that makes normal calls.
- A computer with **Python 3.10+** and **adb** (Android platform-tools).
- **An AI voice**: a free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey) (or a
  Vertex AI project), or an OpenAI API key. See [Voice providers](#voice-providers).

Install adb: macOS `brew install android-platform-tools`; Ubuntu/Debian `sudo apt install adb`; Windows:
download *SDK Platform-Tools* from developer.android.com, unzip, and add the folder to `PATH`.

### Install

```
pipx install .
# or: pip install .
# Windows + bluetooth mode: pipx install ".[bluetooth]"
```

### Set up

```
callora setup
```

A step-by-step wizard does everything below with you, and you can stop it any time (finished steps are saved):

1. **About you**: the name the AI says it's calling for, optional pronouns, your country code.
2. **AI voice**: pick a provider (Gemini is free), enter its key (hidden), install any extra packages,
   and hear a quick voice test.
3. **Connect your phone**: installs adb if needed, then walks you through USB or Wi-Fi pairing (you type
   the pairing code shown on the phone).
4. **Phone check**: finds out whether your phone works over adb alone or needs Bluetooth.
5. **Test call** (optional) to a number you control.

Rerun one step with `callora setup --step you|voice|phone|check|call`. Settings live in
`~/.callora/.env`.

**Setting up through an agent (or a script).** Every step also has a non-interactive command, which is what
`callora guide setup` tells the agent to use:

| Command | Does |
|---|---|
| `callora status [--json]` | What's done, what's missing, and the next command to run |
| `callora setup --owner "Sam" --provider gemini [--country-code 91 --stt/--llm/--tts ...]` | Saves exactly the options given |
| `callora key [gemini openai xai elevenlabs ...]` | Opens a form on `127.0.0.1` in your browser to paste API keys, so keys never pass through the AI (`--stdin` for scripts) |
| `callora phone pair <ip:port> <code>` / `phone connect <ip:port>` / `phone status` | Wireless debugging pairing and connection |
| `callora phone select <device>` | Remember a specific phone from `adb devices` |
| `callora test-voice [--json]` | A short live test of the AI voice, no phone call |
| `callora check --json` | Phone check; saves the audio mode |

The sections below explain the same steps by hand.

#### 1. AI voice and your name

Run `callora setup --step voice` and `--step you`, or set the values in `~/.callora/.env`
(see [Settings](#usage)).

#### 2. Turn on developer options (phone)

**Settings → About phone → Software information**, tap **Build number** 7 times, enter your PIN.
(On many phones Build number is directly under About phone.)

#### 3. Connect the phone over adb

USB is simplest for the first test; wireless is easier day to day.

**USB**
1. In **Settings → Developer options**, turn on **USB debugging**.
2. Plug the phone in and tap **Allow** (tick *Always allow from this computer*).
3. `adb devices` should list the phone as `device`.

**Wireless debugging** (phone and computer on the same Wi-Fi)
1. **Settings → Developer options → Wireless debugging**: turn it on.
2. Tap **Pair device with pairing code**. Keep the dialog open: it shows a 6-digit code and an IP:port.
3. On the computer: `adb pair <ip>:<port>` and type the code. This is done once per computer.
4. `adb devices` should list the phone within a few seconds. If not, `adb connect <ip>:<port>` with the
   address shown at the top of the Wireless debugging screen (not the pairing port).

The connection address can change. callora remembers your phone and uses mDNS to find its
current address. If Wireless debugging switches off, turn it back on and run `callora phone status`.
If discovery is blocked, run `callora phone connect <ip:port>` with the current address from the main
Wireless debugging screen. Pair again only if the computer is missing from **Paired devices**.
If several phones are online during setup, choose one with `callora phone select <device>`
using its entry from `adb devices`. USB is the most reliable connection for a desk phone.

#### 4. Check

```
callora check
```

It copies the phone program to the phone, checks the AI voice settings, and tells you which audio mode your phone
needs. "call audio interception: supported" means you're done.

#### 5. First call

Call a number you control, or an automated service line, before calling a person:

```
callora call "<contact name or number>" --goal "Say hello, explain this is a test of an AI calling assistant, and say goodbye."
```

## Usage

```
callora call <number-or-contact> --goal "what the call should achieve" [options]
callora lookup <name>
callora check
callora setup
```

| `call` option | Meaning |
|---|---|
| `--context "..."` | Facts the AI may share (booking name, order number, limits). It knows nothing else about you. |
| `--max-minutes N` | Hard limit with a polite wrap-up (default 5) |
| `--ring-timeout N` | Seconds to wait for an answer (default 45) |
| `--provider ...` | Which AI voice: `gemini`, `openai`, `grok`, `pipeline`, `local` (default from setup) |
| `--stt`, `--llm`, `--tts` | `pipeline`/`local`: the services to use |
| `--voice`, `--model` | Voice and model (defaults: Kore / `gemini-3.8-live`, marin / `gpt-realtime-2.1`) |
| `--audio phone\|bluetooth` | How call audio reaches the computer |
| `--record` | Also save both sides as WAV files |
| `--yes` | Skip the confirmation prompt |
| `--json` | Print the result and transcript as JSON |

Settings (in `~/.callora/.env`, a `.env` in the current folder, or environment variables):

| Setting | Meaning |
|---|---|
| `CALLORA_PROVIDER` | `gemini`, `openai`, `grok`, `pipeline` or `local` |
| `CALLORA_STT`, `_LLM`, `_TTS` | `pipeline` services, e.g. `deepgram`, `groq:llama-3.3-70b-versatile`, `elevenlabs:<voice id>` |
| `CALLORA_GEMINI_API_KEY` | Gemini API key (also read from `GEMINI_API_KEY`) |
| `CALLORA_GCP_PROJECT` | Use Vertex AI in this Google Cloud project instead (with `gcloud auth application-default login`) |
| `CALLORA_OPENAI_API_KEY` | OpenAI API key (also read from `OPENAI_API_KEY`) |
| `CALLORA_OPENAI_URL` | Realtime endpoint (default `wss://api.openai.com/v1/realtime`) |
| `CALLORA_OPENAI_TRANSCRIBE_MODEL` | Model that transcribes the other person (default `gpt-4o-mini-transcribe`) |
| `CALLORA_OWNER` | Your name, as the AI says it |
| `CALLORA_OWNER_PRONOUNS` | Optional. Without it, the AI refers to you by name only |
| `CALLORA_COUNTRY_CODE` | Country code added to 10-digit numbers saved without one |
| `CALLORA_ADB_DEVICE` | Override the remembered phone with a specific adb transport (serial or ip:port) |
| `CALLORA_AUDIO` | `phone` (default) or `bluetooth` |
| `CALLORA_BT_DEVICE` | Bluetooth mode: part of the audio device name, if it isn't found automatically |
| `CALLORA_MODEL`, `CALLORA_VOICE` | Model and voice for the chosen provider |
| `CALLORA_CALLS_DIR` | Where transcripts go (default `~/.callora/calls`) |

## Bluetooth mode

For phones that fail the check. The computer pairs with the phone like a car kit and receives the call
audio; adb still dials, hangs up and reports call state, so you need both.

While the phone is connected to the computer for calls, **every call's audio goes to the computer**,
including calls you make or take by hand. Turn off *Calls* for the computer in the phone's Bluetooth
settings when you're not using it.

**Linux** (PipeWire recommended; PulseAudio 15+ may work)
1. Pair the phone in your desktop's Bluetooth settings or with `bluetoothctl`. On the phone, make sure
   **Calls** is on for this computer.
2. Install `pactl`, `parec` and `pacat` (package `pulseaudio-utils`; they work with PipeWire).
3. PipeWire must allow the hands-free role (`hfp_hf` in `bluez5.roles`, on by default in recent versions).
   callora switches the phone's Bluetooth profile itself.
4. Set `CALLORA_AUDIO=bluetooth`; `callora check` should list `bluez_input... / bluez_output...`.

**Windows 10/11** (experimental)
1. Pair the phone in **Settings → Bluetooth & devices**; on the phone, keep **Calls** on for this PC.
2. Install with the `bluetooth` extra (above) and set `CALLORA_AUDIO=bluetooth`.
3. Windows names the phone's call-audio devices like `Microphone (<phone> Hands-Free HF Audio)` and may
   only show them during a call. If they aren't found by the phone's name, pass part of the name with
   `--bt-device`.
4. If Phone Link handles calls for this phone, it may take the call audio; quit it if no audio arrives.

## Responsible use

- You are responsible for every call.
- Calls from your number are covered by the consent, recording and unsolicited-call rules where you live
  (for example TRAI in India, TCPA in the US).
- The AI says it is an AI assistant calling on your behalf.
- callora refuses to dial emergency numbers. Call emergency services yourself.
- Transcripts in `~/.callora/calls` contain other people's words. Keep them private.

## Troubleshooting

| Problem | Fix |
|---|---|
| "No authorized connection for the selected phone" | Turn Wireless debugging back on, or plug in USB. If discovery fails, use `phone connect <ip:port>` with the current address. |
| Windows: phone not found over Wi-Fi | Windows Firewall may block adb's discovery. Try `callora phone connect <ip:port>`, or allow adb.exe through the firewall. |
| "Multiple adb devices are online" | Run `adb devices` and choose your phone with `callora phone select <device>`. |
| Check says interception is NOT supported | Use Bluetooth mode on a Windows or Linux computer. |
| Bluetooth: "No Bluetooth hands-free audio for the phone" | Check *Calls* is on for the computer in the phone's Bluetooth settings, and reconnect. On Windows, try during a call or pass `--bt-device`. |
| The call connects but the AI hears nothing | In Bluetooth mode, the phone may be sending audio to other earbuds or a car; disconnect those. |

## Development

```
# Run from the extracted Callora directory
pip install -e .
python tests/test_bluetooth.py        # resampler and Bluetooth bridge logic, no hardware
python tests/test_voice.py            # voice providers (fake OpenAI server) and a simulated call
python tests/test_onboard.py          # setup wizard steps with scripted answers
python tests/pipecat_call_check.py    # a simulated call through a real Pipecat pipeline (macOS, needs services)
tests/linux_audio_test.sh             # Linux Bluetooth audio path in Docker, with virtual devices
```

`src/callora/callaudio.dex` is prebuilt. After changing `android/src/CallAudio.java`, rebuild it with
`python android/build.py` (needs JDK 17+ and the Android SDK with platform 35 and build-tools 35).

## Credits

The adb context workarounds in `CallAudio.java` follow the approach used by
[scrcpy](https://github.com/Genymobile/scrcpy).
