# TabCensus — Browser Tab Poll

A lightweight anonymous poll built with Python + Flask.  
**Question:** *How many browser tabs do you have open right now?*

---

## Run locally

**Step 1 — Open PowerShell inside the `anketa` folder**
> In File Explorer → go into `anketa` → click the address bar → type `powershell` → Enter

**Step 2 — Install Flask (only once)**
```
pip install flask
```

**Step 3 — Start the app**
```
python app.py
```

**Step 4 — Open your browser at**
```
http://localhost:5000
```

> ⚠️ Never open the `.html` files directly — they only work through Flask.

---

## Admin — reset all votes

1. Go to **Results** page → scroll down → click **"Reset votes (admin only)"**
2. Enter the token: `secret123`

To use a custom token, start the app like this:
```
$env:RESET_TOKEN="your_secret"; python app.py
```

---

## File structure

```
anketa/
├── app.py              ← Flask app, all logic
├── votes.json          ← vote storage (auto-created)
├── requirements.txt    ← flask
├── static/
│   └── style.css       ← all styling
└── templates/
    ├── base.html       ← shared layout + nav
    ├── index.html      ← voting page
    ├── results.html    ← results + bar charts
    └── about.html      ← about page
```

---

## Deploy to Render.com (free)

### What you need
- A [GitHub](https://github.com) account
- A [Render.com](https://render.com) account (free)

---

### Step 1 — Create a GitHub repository

1. Go to [github.com/new](https://github.com/new)
2. Name it `anketa` (or anything you like)
3. Set it to **Public**
4. Click **Create repository**

---

### Step 2 — Push your code to GitHub

Open PowerShell inside your `anketa` folder and run:

```
git init
git add .
git commit -m "first commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/anketa.git
git push -u origin main
```

> Replace `YOUR_USERNAME` with your actual GitHub username.

---

### Step 3 — Create a `render.yaml` file

Create a file called `render.yaml` in your `anketa` folder with this content:

```yaml
services:
  - type: web
    name: anketa
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app
    envVars:
      - key: RESET_TOKEN
        value: secret123
```

Then push it:
```
git add render.yaml
git commit -m "add render config"
git push
```

---

### Step 4 — Add gunicorn to requirements.txt

Open `requirements.txt` and make it look like this:
```
flask
gunicorn
```

Push again:
```
git add requirements.txt
git commit -m "add gunicorn"
git push
```

---

### Step 5 — Deploy on Render

1. Go to [dashboard.render.com](https://dashboard.render.com)
2. Click **New** → **Web Service**
3. Click **Connect GitHub** and select your `anketa` repo
4. Render will auto-detect the settings from `render.yaml`
5. Click **Create Web Service**
6. Wait ~2 minutes for the build to finish
7. Your app is live at: `https://anketa.onrender.com`

---

### Step 6 — Set your secret reset token on Render

1. In Render dashboard → your service → **Environment**
2. Find `RESET_TOKEN` → change the value to something secret
3. Click **Save Changes** → Render redeploys automatically

---

### Updating the app after changes

Every time you edit files and push, Render auto-redeploys:

```
git add .
git commit -m "describe your change"
git push
```

---

### ⚠️ Important — votes.json on Render free tier

On Render's free tier the disk resets on every deploy, so `votes.json` gets wiped.  
To fix this:
1. In Render dashboard → your service → **Disks** → **Add Disk**
2. Mount path: `/data`
3. In `app.py` change line 8 to:
   ```python
   VOTES_FILE = "/data/votes.json"
   ```
4. Push the change → votes now survive redeploys

---

## Keep it awake with UptimeRobot (free)

Render's free tier sleeps after 15 minutes of inactivity. UptimeRobot pings it every 5 minutes to keep it awake AND alerts you if it goes down.

1. Go to [uptimerobot.com](https://uptimerobot.com) → create free account
2. Click **Add New Monitor**
3. Fill in:
   - Monitor Type: `HTTP(s)`
   - Friendly Name: `TabCensus`
   - URL: `https://anketa.onrender.com`
   - Monitoring Interval: `5 minutes`
4. Add your email under **Alert Contacts**
5. Click **Create Monitor**

Done — you'll get an email if your app ever goes down.

---

## All endpoints

| Method | URL | What it does |
|--------|-----|--------------|
| GET | `/` | Poll page |
| POST | `/vote` | Submit a vote |
| GET | `/results` | See results |
| POST | `/reset` | Reset all votes (needs token) |
| GET | `/about` | About page |

---

## Edge cases handled

| Situation | Behaviour |
|-----------|-----------|
| Vote twice | Blocked for 24 hours via cookie |
| Invalid option | Rejected |
| Empty reset token | Rejected |
| Wrong reset token | Rejected + 1s delay |
| Correct reset token | Votes reset, cookie cleared |
| Your vote in results | Highlighted with "your vote" badge |
