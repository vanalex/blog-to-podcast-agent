# 📰 ➡️ 🎙️ Blogpost‑to‑Podcast Agent

Turn any blog post into a short, engaging podcast episode in your browser. This Streamlit app:

- Scrapes the blog content with Firecrawl
- Summarizes it into a conversational podcast script with OpenAI (via LangChain/LangGraph)
- Converts the script to speech using ElevenLabs
- Lets you listen and download the MP3


## Demo (How it works)
1. Paste a blog URL
2. Provide your API keys in the sidebar
3. Click “Generate Podcast”
4. The app scrapes → summarizes → speaks → plays audio → offers MP3 download


## Architecture
- UI: Streamlit (`main.py`)
- Scraping: Firecrawl (`FirecrawlApp.scrape(url)` → markdown/text)
- Summarization: OpenAI `gpt-4o` via LangChain + a tiny LangGraph with a single node
- TTS: ElevenLabs (`eleven_multilingual_v2`, voice id `JBFqnCBsd6RMkjVDRZzb`)

All of the above happens on demand in the browser session; nothing is persisted by the app.


## Requirements
- Python 3.12+
- API keys:
  - OpenAI: https://platform.openai.com/ → used for text summarization
  - Firecrawl: https://www.firecrawl.dev/ → used for scraping
  - ElevenLabs: https://elevenlabs.io/ → used for text‑to‑speech
- Internet access

Costs: Using these APIs can incur usage charges in your own accounts.


## Quickstart

### 1) Clone
```
git clone https://github.com/<your-org>/blogpost-to-podcast-agent.git
cd blogpost-to-podcast-agent
```

### 2) Install dependencies
You can use either pip or uv.

- pip
```
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -U pip
pip install .
```

- uv (fast, recommended)
```
# Install uv if needed: https://docs.astral.sh/uv/getting-started/installation/
uv venv
source .venv/bin/activate  # or uv run ... for one‑offs
uv pip install .
```

### 3) Run the app
```
streamlit run main.py
```
Open the URL shown in your terminal (usually http://localhost:8501).


## Using the App
1. In the left sidebar, paste your API keys:
   - OpenAI API Key
   - ElevenLabs API Key
   - Firecrawl API Key
2. Enter a blog URL in the main field.
3. Click “Generate Podcast”.

- The app will show a spinner while it:
  - Scrapes the blog via Firecrawl
  - Summarizes the content into a podcast script with OpenAI
  - Converts the script to speech with ElevenLabs
- When finished, you’ll see:
  - An audio player to listen
  - A download button for `podcast.mp3`
  - The generated summary/script in an expander

Note: Keys are entered in the UI and used only for the current session. The app sets `OPENAI_API_KEY` and `FIRECRAWL_API_KEY` in the process environment at runtime; the ElevenLabs key is passed directly to the client.


## Configuration & Customization
You can tweak behavior directly in `main.py`:

- Model: search for `ChatOpenAI(model="gpt-4o", ...)` to change the model or temperature.
- Prompt: the system message defines voice/style and length (≈2000 characters cap). Adjust as desired.
- Voice: change `voice_id` (`JBFqnCBsd6RMkjVDRZzb`) or `model_id` (`eleven_multilingual_v2`) in the ElevenLabs section.
- Output length: modify the system message instructions if you want shorter/longer scripts.

If Firecrawl returns different shapes, the code already handles `markdown`, `content`, or dict variants.


## Troubleshooting
- Missing keys / disabled button: The Generate button is disabled until all three keys are provided.
- "Unable to extract text": Some pages block scraping or contain minimal text. Try another URL.
- Firecrawl rate limits: Wait and retry; consider upgrading your Firecrawl plan.
- OpenAI errors: Check your key, billing status, and model availability in your region.
- ElevenLabs errors or silent audio:
  - Verify your ElevenLabs key and voice/model IDs
  - Ensure the summary text is non‑empty and within allowed size
- Network/SSL issues on corporate networks: try a personal network or VPN.


## Development
- Project metadata is in `pyproject.toml`
- Main app file: `main.py`
- Python version: `>=3.12`

Install editable for local hacking:
```
pip install -e .
# or with uv
uv pip install -e .
```
Run with live reload (Streamlit auto‑reloads on save by default):
```
streamlit run main.py
```


## Security & Privacy
- Do not commit API keys. Keep your `.env` private if you create one; the app reads keys from the UI, not from files.
- Input URLs and generated text are sent to third‑party APIs you configure; review their privacy policies.


## License
Choose a license and update this section (e.g., MIT, Apache‑2.0).


## Acknowledgements
- Firecrawl for robust scraping
- LangChain & LangGraph for simple orchestration
- OpenAI for summarization
- ElevenLabs for TTS