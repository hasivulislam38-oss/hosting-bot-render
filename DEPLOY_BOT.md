# Hosting Bot — Render.com deploy guide

Bot: `@VvVcghg_bot` (id 8771986956) — token verified working.

## Step by step
1. GitHub-এ নতুন private repo বানান (যেকোনো নাম, যেমন `hosting-bot`).
2. এই ফাইলগুলো repo-তে push করুন:
   - `main.py` (টোকেন বসানো আছে)
   - `security_scanner_free.py`
   - `requirements.txt`
   - `runtime.txt`
   - `Procfile` (`web: python main.py`)
3. https://dashboard.render.com/ → **New + → Web Service**
4. repo টি connect করুন।
5. Settings:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py`
   - **Instance Type:** Free
6. **Environment Variables** (Advanced):
   - `BOT_TOKEN` = `8771986956:AAHI8kd2FN71WPxCyIyuUEu2FIM_V1QdncM`
   - `OWNER_ID` = আপনার Telegram user ID (ঐচ্ছিক; না দিলে প্রথম `/start` করা ব্যবহারকারী owner হবে)
   - `PORT` = Render automatically set করে; কোড সেটা ব্যবহার করে (keepalive server)
7. **Create Web Service** চাপুন।

## Verify
- Log-এ `[keepalive]` এবং bot polling চলতে দেখা যাবে।
- Telegram-এ `@VvVcghg_bot` → `/start` পাঠান; owner-panel আসবে।

## Security note
Token কোডে আছে **এবং** env variable-এও। Render-এ env variable-ই ব্যবহার করুন; repo public হলে কোডের হার্ডকোডেড টোকেনটা সরিয়ে env-এ রাখা ভালো।
