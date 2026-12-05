# config.py
# Every setting for the workshop lives in this one file.
# Change a value, run your code again, and watch what happens.
from pathlib import Path

ROOT = Path(__file__).resolve().parent  # the project folder (where this file is)

# ------------------------------------------------------------
# 1. Which LLM to use  (the ONE switch)
# ------------------------------------------------------------
# "groq", "gemini", "openrouter" or "local" (a small open model run by Ollama)
# Default: OpenRouter, using DeepSeek. See the "openrouter" entry below.
LLM_PROVIDER = "openai"

# All providers speak the same "OpenAI-compatible" API, so switching provider
# only changes the address (base_url), the model name and which key to use.
# "options" are extra settings sent with every request to that provider.
PROVIDERS = {
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4.1-mini",
        "key_name": "OPENAI_API_KEY",
        "options": {"temperature": 0},
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "gpt-4.1-mini",              # or "openai/gpt-oss-120b" (smarter, slower)
        "key_name": "GROQ_API_KEY",
        "options": {"temperature": 0, "reasoning_effort": "low"},  # gpt-oss thinks first; "low" = think briefly
    },
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "model": "gemini-3.5-flash-lite",
        "key_name": "GEMINI_API_KEY",
        "options": {},                              # Gemini 3 ignores temperature, so we send none
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        # DeepSeek's stable chat model on OpenRouter. Other DeepSeek slugs:
        # "deepseek/deepseek-v4.1-flash" (cheaper, 1M context) or "deepseek/deepseek-v3.2".
        "model": "deepseek/deepseek-chat",
        "key_name": "OPENROUTER_API_KEY",
        "options": {"temperature": 0},
        # Optional OpenRouter headers (used for its dashboard/rankings).
        "headers": {
            "HTTP-Referer": "https://github.com/1Baleid/tuwaiq-agent-workshop",
            "X-Title": "Tuwaiq Agent Workshop",
        },
    },
    "local": {
        "base_url": "http://localhost:11434/v1",    # Ollama running on this machine / Colab VM
        "model": "qwen3:4b-instruct",
        "key_name": None,                           # no key needed
        "options": {"temperature": 0},
    },
}

LLM_TIMEOUT_SECONDS = 60     # give up on ONE LLM call after this many seconds
LLM_MAX_RETRIES = 3          # Session 2: how many times to retry a failed call (429, timeout, ...)
MAX_OUTPUT_TOKENS = 800      # longest reply we accept (models that "think" first need room)
# Note for students: choose the limit for the agent you are building:
#   - Q&A agent (agent.py): 800. Replies are short tool calls and answers.
#   - coding agent (harness.py): 8000 (its MAX_REPLY_TOKENS). Replies carry code.

# ------------------------------------------------------------
# 2. Documents and search  (Session 3)
# ------------------------------------------------------------
# Maker_Data contains the 3D printing references used by the site's RAG search.
# Set CORPUS_DIR to another folder to evaluate a different document collection.
import os
CORPUS_DIR = ROOT / os.environ.get("CORPUS_DIR", "Maker_Data")

# OpenAI embeddings are used for both English and Arabic documents. The vectors are normalized in rag.py.
EMBEDDING_MODEL = "text-embedding-3-small"

CHUNK_SIZE = 120             # words per chunk (about one paragraph)
CHUNK_OVERLAP = 20           # words shared by two neighbouring chunks
CHUNK_BY_SECTION = True   # Session 3 fix: True = one chunk per section, labelled with its heading
TOP_K = 3                    # how many chunks one search returns
MIN_SCORE = 0.55             # Session 3: if no chunk scores this high, answer "I don't know"

# ------------------------------------------------------------
# 3. The agent  (Sessions 1-2)
# ------------------------------------------------------------
MAX_STEPS = 5                # most LLM calls the agent may make for ONE question
AGENT_TIMEOUT_SECONDS = 120  # most time the agent may spend on ONE question
MAX_HISTORY_TURNS = 3        # earlier questions + answers the agent remembers in a conversation
VERBOSE = True               # print every step the agent takes
LOG_FILE = ROOT / "logs" / "agent_log.jsonl"   # Session 2: one line per agent event

# ------------------------------------------------------------
# 4. Evaluation  (Session 5)
# ------------------------------------------------------------
EVAL_FILE = ROOT / "eval" / "questions.json"
