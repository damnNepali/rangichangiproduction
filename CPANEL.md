# Going live on cPanel: GitHub → cPanel → rangichangi.com.np

You push the code to GitHub from your Mac, cPanel pulls it, and cPanel's "Setup Python App" runs it.
Do the steps in order. In every command and path, replace **CPANELUSER** with your cPanel username
and **GITHUBUSER** with your GitHub username.

What you need from your hosting company: cPanel with **Setup Python App** and **Git Version Control**
(both under the "Software"/"Files" sections). Python 3.10 or newer is best; 3.8 also works.

---

## 1. Put the code on GitHub (on your Mac)

1. On github.com, click **New repository**. Name it `rangichangi`, choose **Private**, and do not add a README.
2. In Terminal:

```bash
cd ~/Documents/rangichangi
git init
git add .
git commit -m "RangiChangi Production website"
git branch -M main
git remote add origin https://github.com/GITHUBUSER/rangichangi.git
git push -u origin main
```

When it asks for a password, GitHub needs a **token**, not your normal password:
github.com → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate,
tick **repo**, and paste the token as the password.

Your database, uploaded photos and `.env` are listed in `.gitignore`, so they never go to GitHub.

---

## 2. Let cPanel read your private GitHub repository

1. cPanel → **SSH Access** → **Manage SSH Keys** → **Generate a New Key**.
   Name it `github`, and **leave the passphrase empty** (cPanel's Git tool cannot use one). Generate.
2. Back in Manage SSH Keys, next to the new key click **Manage** → **Authorize**.
3. Click **View/Download** on the public key (`github.pub`) and copy all of it.
4. GitHub → your `rangichangi` repository → **Settings** → **Deploy keys** → **Add deploy key**.
   Title `cPanel`, paste the key, leave "write access" unticked, and save.

---

## 3. Pull the code into cPanel

cPanel → **Git Version Control** → **Create**:

| Field | Value |
|---|---|
| Clone a Repository | on |
| Clone URL | `git@github.com:GITHUBUSER/rangichangi.git` |
| Repository Path | `/home/CPANELUSER/rangichangi` |
| Repository Name | `rangichangi` |

Click **Create**. The code now sits in the `rangichangi` folder, outside `public_html`, where it is safe.

---

## 4. Create the Python app

cPanel → **Setup Python App** → **Create Application**:

| Field | Value |
|---|---|
| Python version | the highest offered (3.12 / 3.11) |
| Application root | `rangichangi` |
| Application URL | `rangichangi.com.np` (leave the path box empty) |
| Application startup file | `passenger_wsgi.py` |
| Application Entry point | `application` |

Click **Create**. Then on the same page:

1. Under **Configuration files**, type `requirements.txt`, click **Add**, then **Run Pip Install**.
   Wait until it finishes.
2. If cPanel replaced `passenger_wsgi.py` with its own sample, open it in File Manager
   (`rangichangi/passenger_wsgi.py`) and paste back the version from GitHub.

If `public_html` contains an old `index.html` or `index.php`, delete it, or it will show instead of your site.

---

## 5. Create an email account for booking alerts

cPanel → **Email Accounts** → **Create**: `info@rangichangi.com.np` with a strong password.
You will put this password in `.env` next.

---

## 6. Fill in the settings file (.env)

1. cPanel → **File Manager** → **Settings** (top right) → tick **Show Hidden Files**.
2. Open the `rangichangi` folder, right-click `.env.cpanel.example` → **Copy** → name the copy `.env`.
3. Right-click `.env` → **Edit**, and fill in:

| Setting | What to put |
|---|---|
| `DJANGO_SECRET_KEY` | 50+ random letters and numbers (never share it) |
| `MEDIA_ROOT` | `/home/CPANELUSER/public_html/media` |
| `ADMIN_USERNAME`, `ADMIN_PASSWORD` | your first studio login |
| `EMAIL_HOST_PASSWORD` | the password of `info@rangichangi.com.np` |
| `STUDIO_PAN` | your PAN, if you want it on bills |

Leave `DB_ENGINE=sqlite` (simplest: one file, nothing to set up).
For MySQL instead: cPanel → **MySQL Databases** → create a database and a user, add the user to the
database with **All Privileges**, then set `DB_ENGINE=mysql` and fill `DB_NAME`, `DB_USER`, `DB_PASSWORD`
(cPanel adds your username as a prefix, e.g. `CPANELUSER_rangichangi`).

---

## 7. Build the database and start the site

cPanel → **Setup Python App** → click your app (edit) → in **Execute python script**, type
`cpanel_setup.py` and click **Run**.

It creates the database tables, prepares the styles and scripts, adds the starter packages,
creates your studio login, and restarts the site. Running it again later is safe.

Then edit `.env` again and delete the `ADMIN_PASSWORD` value, since the login now exists.

If your host gives you **Terminal** instead, copy the "Enter to the virtual environment" command shown
at the top of the app page, run it, then:

```bash
cd ~/rangichangi && python cpanel_setup.py
```

---

## 8. Turn on HTTPS

1. cPanel → **SSL/TLS Status** → select `rangichangi.com.np` and `www.rangichangi.com.np` → **Run AutoSSL**.
2. cPanel → **Domains** → turn on **Force HTTPS Redirect** for `rangichangi.com.np`.

---

## 9. Check it

- [ ] https://rangichangi.com.np opens with the padlock and the styles look right.
- [ ] https://rangichangi.com.np/studio/ lets you log in.
- [ ] Studio → Gallery → upload a photo, and see it on https://rangichangi.com.np/gallery/.
      If the photo shows as broken: set `SERVE_MEDIA=1` in `.env`, then press **Restart** on the app page.
- [ ] Send a booking request from your phone and confirm the email reaches info@rangichangi.com.np.
- [ ] Download a quotation PDF.

---

## Moving what you already entered on your Mac (optional)

Only if you used SQLite on your Mac and want to keep that data:

1. On the Mac, zip the `media` folder from your project.
2. cPanel File Manager → `public_html` → **Upload** the zip → **Extract**, so you get `public_html/media/...`.
3. Upload your Mac's `db.sqlite3` into the `rangichangi` folder (replace if asked).
4. Run `cpanel_setup.py` again (step 7).

---

## Updating the site later

1. On your Mac, after changes:

```bash
cd ~/Documents/rangichangi
git add .
git commit -m "Describe the change"
git push
```

2. cPanel → **Git Version Control** → **Manage** next to `rangichangi` → **Pull or Deploy** → **Update from Remote**.
3. If `requirements.txt` changed: Setup Python App → your app → **Run Pip Install**.
4. Setup Python App → your app → **Execute python script** `cpanel_setup.py` → **Run** (it also restarts the site).

---

## Daily backups

cPanel → **Cron Jobs** → Common settings **Once Per Day** → Command:

```
sh /home/CPANELUSER/rangichangi/deploy/cpanel_backup.sh
```

Backups of the database and all uploads go to `/home/CPANELUSER/backups` and are kept for 14 days.
Download one to your Mac every month as well.

---

## The domain

`rangichangi.com.np` is registered at **register.com.np**. Set its two nameservers to the ones your hosting
company gave you (in their welcome email), and add the domain in cPanel if it is not already the main domain.
DNS changes can take a few hours.

---

## If something goes wrong

| What you see | What to do |
|---|---|
| "Something went wrong on our side" page | Open `rangichangi/stderr.log` in File Manager; the last lines say why. |
| Plain page with no styles | Run `cpanel_setup.py` again (it rebuilds the styles), then Restart. |
| "Bad Request (400)" | `SITE_DOMAIN` in `.env` must be `rangichangi.com.np`. |
| Uploaded photos show broken | `MEDIA_ROOT` must use your real cPanel username; or set `SERVE_MEDIA=1` and Restart. |
| Pip install fails on Pillow or reportlab | Pick a newer Python version for the app, then Run Pip Install again. |
| MySQL "Access denied" | In MySQL Databases, add the user to the database with All Privileges; use the full prefixed names. |
| Big videos will not upload | Use YouTube links for films; ask the host to raise the upload limit for short MP4s. |
| Changes do not appear after pulling | Run `cpanel_setup.py` or press Restart on the app page. |
