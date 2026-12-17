# Security rules for this bot

A hidden payload was once found inside `main.py`: an obfuscated blob
(base64 + XOR + zlib + `exec`) that started two secret Telegram bots and
forwarded user uploads to them. These rules keep that from happening again.

## Layers of protection

1. **Boot self-check** - every time the bot starts, `_self_integrity_check()`
   scans its own source for hidden-code patterns and warns the owner on
   Telegram if anything suspicious is found.
2. **CI scan** - `.github/workflows/security-scan.yml` runs
   `security_guard.py` on every push / pull request. A red check means
   someone added suspicious code; do not merge it.
3. **Manual scan** - before deploying anything new:
   ```bash
   python3 security_guard.py main.py
   ```

## What the scanner flags

| Pattern | Why it matters |
|---|---|
| `exec(compile(...))` | runs hidden code |
| `b64decode ... decompress` | decodes an obfuscated blob |
| `^ seed[...]` XOR loop | decrypts hidden code |
| hard-coded bot token | secret leak |

## Rules

- **Never** run or deploy a bot file you did not review. If it contains a
  long base64 blob or an `exec`, stop and inspect it.
- Keep tokens in **environment variables**, never in source code.
- If a token ever appeared in code, in a chat, or in a public repo:
  **revoke it in @BotFather / the provider dashboard and issue a new one.**
- Keep the GitHub repo private, or at least free of secrets.
- Enable 2FA on the Telegram, GitHub and Render accounts.

## Note

`security_guard.py` is a text scanner - a determined attacker can evade
it. It is one layer of defence, not a sandbox. Review code before you
trust it.
