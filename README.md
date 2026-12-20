# Callora

Let Claude Code, Codex, or another AI agent make phone calls from **your Android phone and SIM**. The other person sees your usual number and hears an AI assistant calling on your behalf.

**Free to try with Gemini Live.** Get a [Google AI Studio API key](https://aistudio.google.com/apikey) from a project without billing enabled and choose Gemini in setup. The default model (`gemini-3.8-live`) supports audio input and output on the [rate-limited Gemini API free tier](https://aistudio.google.com/docs/pricing). Normal carrier charges still apply.

## Call studio

![Callora interface](docs/studio.png)

Open **Callora.html** in the extracted project folder to design a call offline. Choose a template, fill in the recipient and goal, and select **Review plan**. Save drafts only on trusted devices. Drafts stay in this browser, and exported JSON includes the recipient and notes in plain text. The studio cannot dial or access API keys.

## Install and run

Use Python 3.10+ and Android 13+ with an active SIM. From this extracted folder run

```sh
uv tool install .
callora studio  # Stop with Ctrl+C or run the next commands in a second terminal
callora setup
callora status
```

Alternatively install with `python -m pip install .` inside a virtual environment. Setup uses Android platform-tools and a configured voice provider. For an exported plan run `callora run /path/to/callora-plan.json`. Verify the resolved number, voice, time limit and goal at the terminal prompt. Only confirm calls you are authorized to make. Use an AI disclosure and obtain any necessary consent. Carrier and provider charges may apply. The CLI stores transcripts locally.

Callora uses `~/.callora` and the `CALLORA_` prefix. Existing settings are kept separate. Run setup to configure this edition. See [usage](docs/usage.md) for advanced settings.

## Use it

```sh
callora call "My salon" --goal "Move my haircut appointment to Saturday afternoon"
```

## Supported voice providers

- **Gemini Live** via Google AI Studio or Vertex AI
- **OpenAI Realtime**
- **Grok Voice** via Pipecat
- **Custom pipeline** via Pipecat, with options such as Deepgram, Claude, and ElevenLabs
- **Local pipeline** with Whisper, Ollama, and Kokoro

See [provider configuration](docs/usage.md#voice-providers) and [setup and troubleshooting](docs/usage.md).

## Attribution

Based on [claude-tele-connect](https://github.com/CyberTron957/claude-tele-connect). Original copyright retained in [LICENSE](LICENSE).

## Privacy and checks

The studio listens only on 127.0.0.1 and serves a single page. It does not receive plans or secrets. Use the same browser and port to reopen your drafts. Opening the HTML directly uses separate browser storage. If local files are restricted, use `callora studio`. The voice panel shows the selected provider, not live device status. Verify availability with `callora status`.

After installing, run `python tests/test_plans.py` to check confirmation and input handling without a phone. The other offline tests cover onboarding, Bluetooth, phone management and simulated voice sessions.
