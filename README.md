# ResolveIQ — IT Incident Triage Assistant

An AI-powered IT Incident Triage Assistant built with **Python**, **Streamlit**, **Google Gemini**, and **xAI Grok**, featuring bilingual **English + Roman Urdu** support and structured incident triage output.

## Features
- **Dual LLM Provider Support:** Switch between Google Gemini (`gemini-3.1-flash-lite` via `google-genai`) and xAI Grok (`grok-2-latest` via OpenAI-compatible API).
- **Structured Triage Output:** Returns strict JSON with `category`, `priority` (`P1`–`P4`), `summary`, `priority_reasoning`, `possible_causes`, `troubleshooting_steps`, `escalation_recommendation`, and a copyable `ticket_summary`.
- **Curated IT Knowledge Base:** Uses domain-specific IT triage instructions in `knowledge.py` with built-in scope/safety guardrails.
- **Bilingual & Preset Examples:** Includes English/Roman Urdu guidance, business impact selection (`Low` to `Critical`), preset incident examples, and additional sample prompts in `sample_Qs.txt`.

## Project Structure
- `app.py` — Streamlit UI, LLM provider switching, and JSON triage output rendering
- `knowledge.py` — Curated IT troubleshooting knowledge base and system instructions
- `sample_Qs.txt` — Sample Roman Urdu / English IT incident queries
- `requirements.txt` — Core Python dependencies
- `.env.example` — Environment variable template

## Getting Started

1. **Clone the repository and install dependencies**
   ```bash
   git clone https://github.com/talhaaleem07/resolveiq-ai.git
   cd resolveiq-ai
   pip install -r requirements.txt
   # If using the optional xAI Grok provider:
   pip install openai
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Add your `GEMINI_API_KEY` (and `XAI_API_KEY` if using xAI Grok).

3. **Run the Streamlit app**
   ```bash
   streamlit run app.py
   ```
