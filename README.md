<p align="center"><sub>Washington University in St. Louis</sub></p>

<h1 align="center">Using the WashU AI API</h1>

<p align="center">
  <b>Documented, ready-to-adapt examples for calling AI models through WashU's secure API gateway</b><br>
  WashU IT Enterprise AI
</p>

> [!WARNING]
> **DRAFT.** These examples are still being reviewed and may change. The
> **[WashU AI API portal](https://askwashu-api.wustl.edu/)** is the source of truth for your URLs, model IDs,
> and settings. If anything here differs from the portal, follow the portal.

---

## What this is

WashU offers secure API access to AI models from OpenAI, Anthropic, Google, and others through a university-managed
gateway. It's for faculty, researchers, and staff who want to call AI models from their own code, scripts, or apps,
with requests routed through a WashU-managed gateway under WashU's agreements. Current models, pricing, and
approvals are on the portal and at [ai.wustl.edu](https://ai.wustl.edu/).

The API itself is only reachable from the WashU network or VPN, so this repository gives you **safe, working examples
with placeholders**. Your real values come from the portal.

| | |
|---|---|
| **Portal** (sign up, get credentials, browse models, code samples) | https://askwashu-api.wustl.edu/ |
| **Current models** (providers, capabilities, pricing, which allow PHI) | Listed on the [portal home page](https://askwashu-api.wustl.edu/); after you sign in, Test Discovery shows which your app can use |
| **Service overview** | [Secure API Access to AI Endpoints](https://it.washu.edu/secure-api-access-to-ai-endpoints/) |
| **Help** (model access, IP allowlisting, questions) | IT Help Desk: ithelp@wustl.edu · 314-933-3333 |

## How it works

```
 your code ──1. client ID + secret──▶  Microsoft Entra token URL  ──▶ access token (≈1 hour)
     │
     └──2. request + both headers──▶  WashU AI API gateway  ──▶  OpenAI / Anthropic / Google model
              Authorization: Bearer <token>
              X-Api-Key: <your API key>
```

1. **Get a token** with the OAuth 2.0 *client-credentials* flow, using your client ID, client secret, and scope.
2. **Call the gateway** with **both** headers. Missing either one returns `401 Unauthorized`.
3. **Use the right format** for the model: OpenAI, Anthropic, or Gemini request bodies each go to their own path.

## Get started in 5 steps

1. **Sign up** at the [portal](https://askwashu-api.wustl.edu/): log in with your **WashU Key**, then click
   **Create APIM Account**. No ticket is required. Copy the **client secret** right away; it's shown only once.
2. **Set up billing:** request a budgeted quota and add a cost center for your app, as the portal describes.
3. **Open Test Config** in the portal and select your app. It shows your token URL, scope, gateway URL, the model IDs
   you can use, and code samples in cURL, Python, .NET, JavaScript, Go, and PowerShell.
4. **Copy `.env.example` to `.env`** and fill it in from steps 1 and 3. `.env` is in `.gitignore`, so it isn't committed.
5. **Connect to the WashU network or VPN** and run the first example:

```bash
cd examples/python
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python 01_check_setup.py      # "Got a token ... Your credentials work."
```

## The examples

Each file starts with a plain-English explanation: what it does, what to set first, the request shape, and what to do
if it fails.

| # | File | What it shows |
|:-:|---|---|
| — | [`examples/python/washu_ai.py`](examples/python/washu_ai.py) | Shared helper: loads settings, gets and caches the token, sends both headers, retries on 429/5xx, explains errors |
| 1 | [`01_check_setup.py`](examples/python/01_check_setup.py) | Get a token to confirm your credentials and network work |
| 2 | [`02_list_models.py`](examples/python/02_list_models.py) | List models, their API format, and whether your app can use them |
| 3 | [`03_chat_openai_format.py`](examples/python/03_chat_openai_format.py) | Chat with an OpenAI-format model (for example, GPT) |
| 4 | [`04_chat_anthropic_format.py`](examples/python/04_chat_anthropic_format.py) | Chat with an Anthropic-format model (Claude) |
| 5 | [`05_chat_gemini_format.py`](examples/python/05_chat_gemini_format.py) | Chat with a Gemini-format model (Google) |
| 6 | [`06_streaming.py`](examples/python/06_streaming.py) | Stream a reply as it's generated |
| 7 | [`07_embeddings.py`](examples/python/07_embeddings.py) | Turn text into an embedding vector |
| — | [`examples/curl/chat.sh`](examples/curl/chat.sh) | The same token + chat flow with plain `curl` |

### The three request formats at a glance

Every model in the discovery list has its own **`base_url`** and **`api_format`**. Add the path for its format:

| `api_format` | URL | Body essentials | Reply text is in |
|---|---|---|---|
| `openai` | `<base_url>/chat/completions` | `model`, `messages` | `choices[0].message.content` |
| `anthropic` | `<base_url>/messages` | `model`, `max_tokens` (required), `messages`, optional `system` | `content[*].text` |
| `gemini` | `<base_url>/generateContent` (or `/streamGenerateContent`) | `model`, `contents[].parts[].text` | `candidates[0].content.parts[0].text` |
| embeddings | `<base_url>/embeddings` | `model`, `input` | `data[0].embedding` |

The helper's `url_for(model_id)` builds these for you from discovery, the same way the portal's Test Config page does,
so your code keeps working if gateway paths change. **Model IDs at WashU can differ from the provider's own names**, so
always copy them from discovery or the portal.

## Troubleshooting

| You see | Likely cause | What to do |
|---|---|---|
| Connection error or timeout | Not on the WashU network | Connect to the WashU VPN |
| `404 Not Found` | The URL is wrong (often an old or hand-typed path) | Build the URL from the model's `base_url` in discovery, or copy it from Test Config |
| `401 Unauthorized` | A header is missing, the token expired, or the key is wrong | Send **both** headers; refresh the token; check your API key in My Apps |
| `403 Forbidden` | Your app isn't allowed to use that model | Check Browse Models, then contact the IT Help Desk to request access |
| `429 Too Many Requests` | Rate limit or quota reached | Slow down and retry (the helper does this); check your quota in the portal |
| Works on your laptop, fails on a server | The server's IP isn't allowlisted | Send the server's static outbound IP and your app name to the IT Help Desk |

## Keep your credentials safe

- **Never put secrets in code or Git.** Use environment variables, a `.env` file that's ignored by Git, or a key vault.
- **Rotate without downtime.** Each app can have two client secrets at once: add a new one, deploy it, confirm it
  works, then delete the old one in the portal.
- **Rotate the API key** if it may have been exposed or someone with access leaves. The old key stops working immediately.
- **Everyone on your app's team can see its credentials.** Add only people who need them, and tell them when you add
  or remove them.
- **Cache tokens.** Request a new token only when the old one is close to expiring (the helper does this for you).

## Data and responsible use

- **Classify your data before you send it.** Use only models the portal marks as approved for sensitive data when
  your work involves PHI or other regulated data, and only if your IRB protocol or data use agreement allows it.
  When in doubt, ask the IT Help Desk first.
- **You pay for tokens in and out.** Each response includes token usage. Streaming costs the same as non-streaming.
- Read WashU's [responsible use of AI guidance](https://ai.washu.edu/washu-responsible-use-of-ai/).

## About this repository

- **Read-only, for WashU internal use.** WashU faculty, staff, and students may download a copy and adapt the examples for university work; see [LICENSE](LICENSE).
- **Placeholders only.** There are no real URLs for internal systems, credentials, or tokens in this repository.
- **Tested** against the live WashU AI API gateway (December 2026). Use the portal's Test Config samples as the
  reference for your app.

---

<p align="center"><sub><b>DRAFT</b> · WashU IT Enterprise AI · Washington University in St. Louis<br>
Examples are provided as-is for education. The WashU AI API portal and WashU policy govern. For WashU internal use; see <a href="LICENSE">LICENSE</a>.</sub></p>
