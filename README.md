# RangiChangi Production

Public website and studio dashboard, built with Django, HTMX, plain CSS and plain JavaScript.

## Run it on your computer

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser  # your studio login
python manage.py seed             # starter packages (add --demo for sample bookings)
python manage.py runserver
```

- Website: http://127.0.0.1:8000/
- Studio dashboard: http://127.0.0.1:8000/studio/

## What is where

| Area | Address | What it does |
|---|---|---|
| Website | `/` | White homepage with scroll animations, gallery, packages, date checker and booking form |
| Overview | `/studio/` | Month totals, calendar, new enquiries, upcoming events |
| Bookings | `/studio/bookings/` | Booking name, email, contact, location, event, date, timing, total, advance, balance, printable bill |
| Business bills | `/studio/invoices/` | Social media management and other business bills with service lines, printable |
| Packages | `/studio/packages/` | Name, price, cover image and "package includes" shown on the website |
| Quotations | `/studio/quotations/` | Client quotations with events, package includes, prices, complimentary items, 20% advance, delivery date; download as PDF; turn into a booking |
| Invitations | `/studio/invitations/` | Wedding cards at `/groom-weds-bride/`: couple, photos, music, ceremonies, countdown, RSVP and wishes |
| Gallery | `/studio/gallery/` | Add, edit, replace and delete photos (one or many at once); add YouTube or MP4 videos. Shown on the public page `/gallery/` |
| Homepage media | `/studio/media/` | Showreel, gimbal, drone and light photos for the homepage |

## Your photos

Upload them in **Studio → Media**. For the gimbal, drone and light, use PNG files with a
transparent background so they sit cleanly on the white page. The drone and light should face right.
Upload many at once in Media → Gallery, or import a whole folder from your Mac:

```bash
python manage.py import_photos ~/Pictures/weddings --type wedding --featured
```

Types: wedding, engagement, reception, haldi, bratabandha, pasni, birthday, live, drone, product, ad, social, website, documentary, other.

## Nepali dates

Every date is chosen and shown in Bikram Sambat (B.S.), with the English date beside it.
Date pickers have three drop-downs (साल, महिना, गते) and show the English date underneath as you choose.
The calendars on the website and dashboard run by Nepali months. The database stores the English date,
so sorting, the countdown and calendar links keep working. Quotation PDFs print the B.S. date in English
letters (29 Asoj 2083 B.S.) followed by the English date.

## Where HTMX is used

- Website: package tabs, month navigation, date check, request form.
- Dashboard: live booking search and filters, date-clash check while typing a booking,
  confirm or decline enquiries, calendar navigation, bill lines, removing gallery photos.

## Settings to change (`config/settings.py`)

- `STUDIO`: name, address, phone, PAN and the terms line printed on bills.
- `MAX_EVENTS_PER_DAY`: raise it if you run more than one crew.

## Going live

- **cPanel hosting (GitHub → cPanel):** follow **CPANEL.md**.
- **Your own VPS:** follow **GO-LIVE.md**.

## Wedding invitations

1. **Studio → Invitations → New invitation.** Enter the groom and bride (English, and Devanagari if you like),
   parents, photos, music, and the wedding and engagement date, time and venue.
2. On the next screen add more ceremonies (mehendi, haldi, sangeet, janti, reception), the B.S. date for each,
   a Google Maps link, and pre-wedding photos.
3. Share the link, e.g. `rangichangi.com.np/ram-weds-sita/`. Type a guest's name to make a personal
   link (`?to=Hari%20Mama`) and the card greets them by name.
4. Guest replies and wishes appear on the same screen.

- **Card language:** Nepali (default) or Hindi wording for the fixed text (ceremony names, countdown, buttons).
- **Themes:** Sindoor (red and gold), Emerald (green and gold), Marigold (ivory and saffron).
- **Music:** starts when the guest taps "Open", since phones block sound before a tap. Use MP3, and only songs you have the right to use.
- **Preview:** untick "Published" to see a card yourself before the family shares it.
