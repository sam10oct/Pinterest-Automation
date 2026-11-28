# PinBot — Pinterest Affiliate Autopilot (Pakistan-friendly, no Payoneer, $0 cost)

**How you earn:** PinBot makes pins about home decor → people click → they land on Amazon
or a brand store with YOUR affiliate link → they buy → you get a commission → Amazon pays by
US bank transfer (ACH) into **Elevate Pay**, Impact pays by wire into **nSave** → you withdraw
to your Pakistani bank. (No Payoneer, no PayPal.)

**What is automatic (90–95%):** choosing trending topics, writing SEO titles/descriptions,
finding photos, designing pins, choosing boards, building affiliate links, scheduling,
never repeating itself.
**What you do:** one-time setup (~2–3 hours) + **10 minutes once a month** (upload 1 file).
Once Pinterest gives you "Standard" API access → **0 minutes a month**.

> ⚠️ Honest truth: Pinterest takes **2–6 months** to send real traffic to a new account.
> First earnings are usually small. It grows as pins pile up — pins keep getting clicks
> for months/years. Do not stop in month 2.

---

## How you get paid (Elevate for Amazon, nSave for Impact)

| Program | Pays into | How | Why |
|---|---|---|---|
| **Amazon Associates** | **Elevate Pay** – US routing + account number | Direct Deposit → *United States* (ACH) | Amazon needs a US routing number; nSave has no ACH for you. Receiving ACH on Elevate is free |
| **Impact.com** | **nSave** – SWIFT/IBAN details | International wire | Receiving wires on nSave is free (Elevate charges ~$30 per incoming wire) and keeps this money separate |
| **Upwork** | Elevate Pay | as now | no change |

> Ask nSave in-app chat: *"Why is ACH (USA) not available on my USD account, and how can I
> enable it?"* If they enable it later, you can move Amazon to nSave ACH so Elevate is only
> for Upwork.

Always use **exactly** the name shown on the receiving account (same spelling, same order),
or payments can bounce.

### Other payout options for Pakistan (backup list)
| Option | Gives US routing (ACH)? | Notes |
|---|---|---|
| **nSave ACH** | ✅ (after extra verification) | nSave says it issues ACH details after verification – ask support to enable |
| **Payoneer** | ✅ | Most used for Amazon in Pakistan (you said you prefer not to) |
| **Hawala** | ✅ (claimed, Lead Bank) | New; Pakistan availability not confirmed – check before trusting |
| **Pakistani bank USD / Freelancer account** (HBL, Meezan, UBL…) | ❌ SWIFT only | OK for Impact/wire programs, not Amazon. Wires can cost $15–40 |
| **US LLC + Wise Business / Relay** | ✅ real US business bank | Costs ~$100–300+ setup + yearly fees; Mercury refuses Pakistan residents. Only worth it at $500+/month |
| SadaPay / NayaPay | ❌ | Good for spending/withdrawing PKR, not for receiving from Amazon |
| Wise personal, PayPal | ❌ | Not available for Pakistan residents |

### ⚠️ Protect your Elevate account (Upwork money is there too)
Elevate's policy says it *"does not accept users with unknown sources of income"* and may run
"source of funds" checks, usually on bigger amounts. Accepted proof: **statements of earnings
or invoices**. So make Amazon income easy to explain:

1. **Ask Elevate BEFORE adding it in Amazon** (in-app chat) and screenshot the reply:
   > *"Hello, I am a freelancer already receiving Upwork payments. I also want to receive
   > affiliate marketing commissions from Amazon Associates (Amazon.com Services LLC) by ACH
   > into my Elevate USD account. Is this income type allowed, and which documents will you
   > need as source of funds? I can provide Amazon payment statements, earnings reports and
   > my W-8BEN tax form."*
   ✅ **Elevate answered YES (2026-11-13):** Amazon and Impact payments are allowed **by ACH**
   to the correct account details. No inbound limits, no account hold, but compliance may
   review a payment and ask for documents (invoices/contracts → send the proof pack below).
   Keep that email saved as a PDF in your proof folder.
2. **Every month save a proof pack** in a folder (e.g. `Google Drive/Affiliate Proof/2026-12/`):
   - Amazon Associates → **Reports → Earnings** → Download
   - Amazon Associates → **Account → Payment History** → screenshot of each payment
   - Impact → **Finance → Payment history / Withdrawals** → Download
   - A copy of your submitted **W-8BEN / tax interview** (once)
   - Screenshot of your **Pinterest profile + analytics** (shows the real business)
   If asked, send these the same day – fast answers = short holds.
3. **Don't keep big balances in Elevate.** Withdraw Upwork and Amazon money to your
   Pakistani bank soon after it arrives – if a hold ever happens, less money is stuck.

---

## PHASE 1 — Free accounts (do in this order)

### Step 1. Your payout details — already have both accounts ✅
- **Elevate app → USD account details:** Routing number (9 digits), Account number,
  Bank name, Checking. → for **Amazon**.
- **nSave app → USD account → SWIFT (International):** Name, IBAN, BIC/SWIFT, Bank name and
  address. → for **Impact** (later).
Never post these details publicly (GitHub, groups). PinBot never needs them.

### Step 2. Pinterest Business account — free
1. **pinterest.com/business/create** → make a NEW account with a new Gmail.
2. Name: **Cozy Nest Ideas** (or your own brand – also change `brand_name` in `config.yaml`).
3. Bio: `Cozy, budget-friendly home decor & organization ideas 🏡 Some links are affiliate links.`
4. Manually **save 10–20 pins from others** in home decor for the first 2–3 days
   (this "warms up" a new account so it isn't flagged as a bot).
5. Pin for 2–3 weeks first (Step 9–10) — brands approve you more easily when your profile
   already has pins and some views.

### Step 3. Amazon Associates — free, approved instantly (START HERE)
1. **affiliate-program.amazon.com** → Sign up (amazon.com = US store, biggest buyers).
2. Website/Mobile list: enter your **Pinterest profile URL**.
3. Store ID → this becomes your tag, like `cozynest-20`. **Copy it** → put it in `.env` as
   `AMAZON_TAG=cozynest-20`.
4. **Payment:** *Direct Deposit* → bank country **United States** → enter your
   **Elevate routing number + account number** (Checking) – only after Elevate said OK (see above).
5. **Tax interview:** non-US person, Pakistan → W-8BEN. Free, 5 minutes.
6. Add to your Pinterest bio: *"As an Amazon Associate I earn from qualifying purchases."*
7. ⚠️ You need **3 sales within 180 days** or the account closes (re-applying is free).
   Amazon pays ~60 days after the end of each month, once you have $10+.

### Step 3b. Impact.com partner account — free (higher commissions, add after ~3 weeks)
1. **impact.com** → *Sign up* → **Partner / Creator** (not Brand).
2. Promotional method: *Social media* → add your **Pinterest profile URL**.
   Describe it: *"Home decor & organization inspiration pins for a US/UK audience."*
3. **Settings → Finance → Payout details** → choose **international wire / bank transfer** →
   enter your **nSave SWIFT details** (name, IBAN, BIC/SWIFT, bank name + address,
   bank country United Kingdom, currency USD).
4. Tax form: fill the **W-8BEN** (non-US person, Pakistan). Free, 5 minutes.

### Step 4. Join brands and put them in PinBot
1. In Impact → **Brands → Marketplace** → search **"home decor"**, **"furniture"**,
   **"bedding"**, **"home organization"**, **"kitchen"**.
2. Click **Apply** on 10–20 brands (more applications = more approvals). Prefer brands that
   show **global / worldwide** or US+UK, and a commission of **5%+**.
3. When a brand approves you → open it → **Create Link** → copy the tracking link.
   It looks like: `https://BRAND.sjv.io/c/1234567/89012/3456`
4. Open `config.yaml` → under `affiliates:` fill in one block per brand:
```yaml
  - name: "brand-name"
    enabled: true
    search_url: "https://www.brand.com/search?q={query}"   # brand site → search "test" → copy URL, replace test with {query}
    link: "https://BRAND.sjv.io/c/1234567/89012/3456?u={url}"
```
   PinBot then sends every pin to that brand's search results for the pin's product
   (e.g. "boho bedroom rug"), and Impact tracks the sale. Pins are spread across all
   enabled brands automatically.

### Step 5. Gemini AI key (writes the pins) — free
**aistudio.google.com/apikey** → sign in with Gmail → **Create API key** → copy it.
Do NOT add a credit card — the free tier is enough.

### Step 6. Pexels key (beautiful photos) — free
**pexels.com/api** → sign up → "Your API key" → copy it.

---

## PHASE 2 — Run it on your laptop (test)

Open the folder in VS Code → Terminal:

```powershell
pip install -r requirements.txt
New-Item .env   # then paste your keys into it (see below)
```

Open `.env` and paste your keys:
```
AMAZON_TAG=cozynest-20
GEMINI_API_KEY=AIza....
PEXELS_API_KEY=....
```

Test (makes 3 pins, posts nothing):
```powershell
python -m pinbot test
```
Look in `output/images/` — you should see 3 pins with real photos and AI titles, and the
affiliate link of each pin is printed.

---

## PHASE 3 — Put it on autopilot (GitHub, free, laptop can be OFF)

### Step 7. Create the GitHub repo
1. **github.com** → sign up (free) → **New repository** → name `pinbot` → **Public** →
   Create. (Public is needed so Pinterest can download the images. Your keys stay secret.)
2. In VS Code terminal:
```powershell
git init
git add .
git commit -m "PinBot"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/pinbot.git
git push -u origin main
```
`.env` is **not** uploaded (it's in `.gitignore`) — good.

### Step 8. Add your keys as GitHub Secrets
Repo → **Settings → Secrets and variables → Actions → New repository secret**. Add:
`AMAZON_TAG`, `GEMINI_API_KEY`, `PEXELS_API_KEY`
(later also `PINTEREST_APP_ID`, `PINTEREST_APP_SECRET`, `PINTEREST_REFRESH_TOKEN`).

### Step 9. Create the boards on Pinterest (one time, 3 minutes)
Create these 6 boards with EXACTLY these names (see `config.yaml`):
`Bedroom Decor Ideas`, `Living Room Ideas`, `Kitchen Organization`,
`Small Space Hacks`, `Bathroom Decor`, `Cozy Home Aesthetic`.

### Step 10. Generate your first month of pins
Repo → **Actions** tab → enable workflows → **PinBot** → **Run workflow** → task `csv` → Run.
Wait ~20–40 min. It creates 150 pins (5/day × 30 days) and a CSV in `output/`.
After this it runs **automatically on the 1st of every month**.

### Step 11. Upload to Pinterest (your only monthly job — 10 minutes)
1. In the repo open `output/` → click the newest `pinterest_bulk_upload_....csv` → **Download raw file**.
2. Pinterest → **Create → Bulk create Pins** → **Upload .csv** → choose the file.
3. Pinterest schedules all pins at the dates/times in the file. Done for the month. ✅

---

## PHASE 4 — 100% automatic (no monthly upload)

### Step 12. Pinterest API app
1. **developers.pinterest.com/apps** → Connect app → fill the form
   (App name `PinBot`, website = your GitHub repo URL, purpose: *"Schedule and publish my own
   pins from my own content to my own business account"*).
2. Redirect URI: `http://localhost:8085/`
3. You get **Trial access** (pins visible only to you). Put App ID + Secret in `.env`, then:
```powershell
python -m pinbot auth      # browser opens -> click Allow
python -m pinbot post 1    # posts 1 test pin
```
4. **Record your screen** doing steps above (login → Allow → pin appears) and request
   **Standard access** in the developer portal with that video. Review takes 1–4+ weeks.
5. When approved: copy `PINTEREST_REFRESH_TOKEN` from `.env` + App ID/Secret into GitHub
   Secrets, then repo **Settings → Secrets and variables → Actions → Variables** →
   New variable `PINBOT_MODE` = `api`.
   Now GitHub posts 5 pins/day by itself. Stop uploading CSVs. **100% automatic.**

---

## Monthly checklist (5 min)
- Impact → **Reports**: clicks & commissions per brand. Disable (`enabled: false`) brands
  that get clicks but no sales; apply to new brands.
- Pinterest Analytics → which boards get most clicks → add more of that topic in `config.yaml`.
- Amazon Associates → Reports: clicks, orders, earnings.
- Amazon pays into **Elevate**, Impact into **nSave** → withdraw to your Pakistani bank when
  you like (fewer, bigger withdrawals = fewer fees).

## Rules to avoid a Pinterest ban
- Never more than ~10 new pins/day on a new account. Never the same image twice (PinBot handles this).
- Keep the affiliate disclosure (PinBot adds it to every description).
- Don't put link shorteners (bit.ly etc.) on affiliate links.

## Commands
| Command | What it does |
|---|---|
| `python -m pinbot test` | 3 sample pins, nothing posted |
| `python -m pinbot csv` | 30 days of pins + bulk-upload CSV |
| `python -m pinbot auth` | connect Pinterest (API mode) |
| `python -m pinbot boards` | create boards via API |
| `python -m pinbot post 5` | post 5 pins now via API |
