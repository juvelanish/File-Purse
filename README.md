# 📁 FilePurse

> ⚠️ **This project is experimental, insecure, and ``messy``.  
> Use only for learning or testing – do _not_ store sensitive data.**

A tiny Telegram bot acting as a mini‑cloud service. Files are encrypted per user and stored in a folder named after their chat ID. Retrieval is possible via a simple code or a "unicode" shortcut.

---

## 🚀 Features

- Creates a personal directory on first `/start` command
- Sets a 4‑6 character access code per user
- Accepts documents, photos, videos, audio, stickers, etc.
- Files are encrypted using `cryptography.Fernet` and stored locally
- Retrieve files with `/ret <code>` or `/unicode <shortcode>`
- Built with `python-telegram-bot` and `python-dotenv`

---

## 🛠️ Setup

1. **Clone the repo**
   ```bash
   git clone <your-repo-url>
   cd FilePurse
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate        # Windows
   pip install -r requirements.txt   # or install telegram, cryptography, dotenv
   ```

3. **Set your bot token**
   Create a `.env` file with:
   ```
   FP_TOKEN=your_telegram_bot_token_here
   ```

4. **Run the bot**
   ```bash
   python Filepurse.py
   ```

---

## 📂 Project structure

```
data.json           # stores user codes
Filepurse.py        # main Telegram bot logic
Mill.py              # simple encryption / data handling
plygrund.py          # (unused/unknown)
__pycache__/         # Python caches
```

---

## ⚠️ Warnings

- **No authentication or rate limits.**
- **Code validation is minimal.**
- **Everything is stored locally, only weakly encrypted.**
- **Not suitable for real‑world use** – use only for proof‑of‑concept or learning.

---

## 📝 Notes

Feel free to refactor, clean up, or secure as you like. This repo is intentionally unsafe and messy per the author's own comment 😊

> Made for fun and experimentation.  

