# Going live: rangichangi.com.np

Work through these in order. Each step says what you need and how you know it worked.
Steps 1 to 3 need no server; do them while the domain is being approved.

---

## 1. Prepare the content (on your Mac)

Run the site locally (`python manage.py runserver`) and fill it in through **Studio**:

- [ ] **Packages:** replace the sample names, prices and "includes" with your real ones. Add a cover photo to each.
- [ ] **Media → Gallery:** upload at least 8 to 12 of your best photos, each with the right type
      (wedding, pasni, product, and so on). These fill "Recent work", the hero photo and the hover previews.
- [ ] **Media → Homepage slots:** showreel video (MP4, under 25 MB), and if you have them, PNG cut-outs of
      your gimbal, drone and Godox light.
- [ ] **Studio details:** check the name, address and phone in `config/settings.py` under `STUDIO`.
- [ ] **Delete the sample data:** the "Sample:" bookings, the sample bill and the Aarav weds Sita invitation.
- [ ] **Test a booking yourself:** fill in the form on the homepage, then confirm it appears under Overview → New enquiries.

Tip: photos look best around 2000 px on the long side. Larger files only slow the site down.

---

## 2. Register the domain

`.com.np` domains are registered free through the official registry at **register.com.np**.

- [ ] Create an account and apply for `rangichangi.com.np`.
- [ ] Have ready: a scan of your citizenship certificate (for an individual), or the company registration
      and PAN certificate (for a registered business), and a cover letter if the form asks for one.
- [ ] The form asks for **two nameservers**. Use your server provider's nameservers, or Cloudflare's (free)
      if you prefer managing DNS there. You can change them later.
- [ ] Approval usually takes from a few hours to a few working days. Check register.com.np for the current rules.

Done when: you receive the approval email.

---

## 3. Set up email alerts

So you get an email for every booking request, and clients get a confirmation.

- [ ] Use a Gmail account for the studio (or your own domain email later).
- [ ] Turn on 2-Step Verification on that Google account.
- [ ] Google Account → Security → **App passwords** → create one called "RangiChangi website". Copy the 16 letters.
- [ ] Keep it for the `.env` file in step 5.

---

## 4. Get a server

A small Linux server (VPS) runs the site, the database and the photos.

- [ ] Choose a provider: DigitalOcean, Hetzner, Vultr, Linode, or a Nepali VPS host if you prefer local billing.
- [ ] Plan: **Ubuntu 24.04**, 2 GB RAM, at least 50 GB disk. Pick a data centre in Singapore or India for speed in Nepal.
- [ ] Add your Mac's SSH key when creating it, or note the root password.
- [ ] Note the server's **IP address**.

Point the domain at it (at your DNS provider, once the domain is approved):

| Type | Name | Value |
|---|---|---|
| A | `@` | your server IP |
| A | `www` | your server IP |

Done when: `ping rangichangi.com.np` on your Mac shows your server IP.

---

## 5. Install the site on the server

On your Mac, upload the project (run this from the folder that contains `rangichangi`):

```bash
scp -r rangichangi root@YOUR_SERVER_IP:/root/
```

Then log in to the server:

```bash
ssh root@YOUR_SERVER_IP
```

Everything below runs **on the server**.

**5a. Install the software**

```bash
apt update && apt upgrade -y
apt install -y python3-venv python3-dev build-essential postgresql nginx certbot python3-certbot-nginx ufw
```

**5b. Create a user for the site and move the code**

```bash
adduser --disabled-password --gecos "" rangichangi
mv /root/rangichangi /home/rangichangi/app
chown -R rangichangi:rangichangi /home/rangichangi/app
usermod -aG rangichangi www-data
```

**5c. Create the database** (choose a strong password and write it down)

```bash
sudo -u postgres psql -c "CREATE USER rangichangi WITH PASSWORD 'CHOOSE-A-STRONG-PASSWORD';"
sudo -u postgres psql -c "CREATE DATABASE rangichangi OWNER rangichangi;"
```

**5d. Install Python packages and fill in the settings**

```bash
sudo -iu rangichangi
cd ~/app
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-vps.txt
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
nano .env
```

In `.env`, fill in:
- `DJANGO_SECRET_KEY`: the long text the command above printed
- `DB_PASSWORD`: the database password from 5c
- `STUDIO_EMAIL`: where booking alerts should go
- `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`: the Gmail address and app password from step 3
- `STUDIO_PAN`: your PAN, if you want it on bills

Save with Ctrl+O, Enter, then Ctrl+X.

**5e. Build the database, your login and the static files**

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed
python manage.py collectstatic --noinput
python manage.py check --deploy
exit
```

Two warnings about "HSTS subdomains" and "preload" are expected; leave them.

To bring over the packages, photos and invitations you already entered on your Mac, ask for the
"move my local data" steps; it is a short extra.

**5f. Start the site and the web server**

```bash
cp /home/rangichangi/app/deploy/gunicorn.service /etc/systemd/system/rangichangi.service
systemctl daemon-reload
systemctl enable --now rangichangi

cp /home/rangichangi/app/deploy/nginx.conf /etc/nginx/sites-available/rangichangi
ln -s /etc/nginx/sites-available/rangichangi /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx

chmod 750 /home/rangichangi
```

**5g. Turn on HTTPS (the padlock) and the firewall**

```bash
certbot --nginx -d rangichangi.com.np -d www.rangichangi.com.np
ufw allow OpenSSH && ufw allow "Nginx Full" && ufw --force enable
```

Certbot asks for your email and renews the certificate automatically.

Done when: https://rangichangi.com.np opens with a padlock, and /studio/ asks you to log in.

**5h. Daily backups**

```bash
sudo -iu rangichangi
crontab -e
```

Add this line, save, and exit:

```
30 2 * * * /home/rangichangi/app/deploy/backup.sh
```

Backups land in `/home/rangichangi/backups`. Copy one to your Mac each month:
`scp root@YOUR_SERVER_IP:/home/rangichangi/backups/* ~/Backups/`

---

## 6. Test everything on the live site

- [ ] Homepage loads fast on your phone over mobile data.
- [ ] Send a booking request from your phone. You receive the email, the client gets a confirmation,
      and it shows under Overview → New enquiries.
- [ ] Confirm it, add the total and advance, print the bill, and check the date now shows as booked on the homepage.
- [ ] Create a test invitation, open it on a phone, tap Open, and check the music and the guest-name link. Then delete it.
- [ ] Upload a gallery photo from the dashboard and see it on the homepage.

---

## 7. Bring people to it

- [ ] **Google Business Profile** (business.google.com): add the studio at Ramshahpath, Putalisadak,
      the website, phone, hours and 20 or more photos. This is what shows on Google Maps.
- [ ] **Google Search Console** (search.google.com/search-console): add the domain and submit
      `https://rangichangi.com.np/sitemap.xml`.
- [ ] Put the website link in your Instagram, Facebook and TikTok bios, and in your WhatsApp Business profile.
- [ ] Add "Book online: rangichangi.com.np" to your reels, visiting cards and bills.
- [ ] After every wedding, send the couple's invitation link with your credit at the bottom. Every guest who opens it sees your name.

---

## How a booking works day to day

1. A client sends the form on the website. You get an email, and it appears under **New enquiries**.
2. You call them, agree the package and price, and take the advance (cash, bank, eSewa or Khalti).
3. Press **Confirm**, then open the booking and enter the total cost and advance.
4. The date now shows as booked on the website. Print the bill for the client.
5. For weddings, press **Card** to make their online invitation.

---

## Updating the site later

When you get new code, upload it to the server (only the changed files, or the whole folder without `.env`,
`media` and `venv`), then on the server:

```bash
sudo -iu rangichangi
cd ~/app && source venv/bin/activate
pip install -r requirements-vps.txt
python manage.py migrate
python manage.py collectstatic --noinput
exit
systemctl restart rangichangi
```

---

## Optional next steps

- **Online advance payment** with Khalti or eSewa, so a booking is held the moment the advance is paid.
  It needs a merchant account with them first.
- **SMS alerts** for new bookings through a Nepali SMS gateway.
- **Your own email address** such as hello@rangichangi.com.np (Zoho Mail has a free plan).
