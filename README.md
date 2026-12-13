# OpenAI media rules for Mihomo

Public IP prefixes from [ChatGPT Voice](https://openai.com/chatgpt-voice.json) and the SRTP media lists in [OpenAI SIP documentation](https://developers.openai.com/api/docs/guides/voice-sip). This is a community conversion, not a complete list of OpenAI endpoints.

Use `https://raw.githubusercontent.com/Hercu1es/clash-rules/main/openai-realtime-media.yaml` as an HTTP rule provider with behavior `ipcidr`, format `yaml` and interval `86400`.

The workflow checks daily at 20:17 UTC and supports manual runs. It only commits changed prefixes. If a fetch, format check or size check fails, the previous file stays available. Inspect failed runs before adjusting safeguards. GitHub may disable scheduled runs after 60 days of repository inactivity. Re-enable the workflow in Actions if needed.

To reproduce with Python 3.10 or newer, run `python -m unittest -v` and then `python update.py`.
