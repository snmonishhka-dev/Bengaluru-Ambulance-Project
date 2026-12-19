# Bengaluru Ambulance Desk

A classroom adaptation of the SwiftAid Ambulance Tracking System (MIT license; copyright 2024 Lusan Sapkota), with the original license retained. Features reworked Flask/SQLite request, dispatch, distance search, and tracking flows, omitting external visual assets, email notifications, Google Maps API keys, PDF reports, admin account management, and speed/ETA estimation.

## Run locally
Install Python 3.10+ and open a terminal in this folder:

```sh
python -m venv .venv
```
Activate the environment: Windows PowerShell: `.\.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python app.py
```
Open http://localhost:5000. SQLite creates `ambulance.db` automatically.

## Accounts
| Role | Username | Password |
|---|---|---|
| Patient | patient | patient123 |
| Hospital | hospital | hospital123 |

## Demonstration
1. Sign in as patient. Enter fictional name and contact, choose Basic or Emergency, use live browser location or Bengaluru demo location. For Basic, choose a radius and nearby hospital. For Emergency, the closest listed hospital is selected automatically regardless of radius. Submit the request.
2. Open http://localhost:5000 in a second normal tab and sign in as hospital. Both roles remain signed in independently. Log out from each dashboard separately. Enter a fictional driver and vehicle number, select simulated movement, and dispatch.
3. In the patient window, open View tracking (refresh dashboard if necessary). The marker moves from the hospital towards pickup over two minutes; status remains dispatched until hospital marks completed. The demo is not road routing or real GPS.
4. For real device GPS, choose Live device GPS instead when dispatching. Open tracking as hospital on the GPS-sharing device, click Start sharing, and allow location. Patient tracking polls the stored GPS coordinates every three seconds. Keep the sharing page open. The device must physically travel with the ambulance for genuine tracking. Browser geolocation requires localhost or HTTPS; remote-device use needs a properly secured HTTPS deployment.

The hospital list is a small built-in Bengaluru sample with approximate coordinates and straight-line distances. It does not verify opening hours, availability, emergency capabilities or road distances. No API key needed; internet required for Leaflet and OpenStreetMap map tiles. The rest works locally without internet once Flask is installed.

This is a single-patient-account classroom prototype, not a production or emergency service. Demo credentials and fallback secret are intentionally simple, no registration or separate driver account. Do not enter real medical or personal data. Delete ambulance.db with the server stopped to reset demo requests.

## Hospital request alert
Open the hospital dashboard and click Enable alert sound (a test beep plays). Keep the page open. It checks for newly inserted requests every three seconds using `/new_requests?after=ID`. New bookings cause a short double beep and a visible notice with the latest request ID/type. Click Refresh requests to load the new cards; this avoids interrupting unfinished driver assignments. Enable sound again after a page reload if needed. Existing requests do not trigger a beep on page load. Browser audio permissions, muted tabs and background throttling can affect alerts; this is not a guaranteed emergency notification service.

## Team Members

* **Monishka** (`@snmonishhka-dev`) – Team Lead & Backend
* **Rupesh Awasthi** (`@awasthirupesh41-web`) – Frontend
* **Ritisha** (`@ritishacse26-hue`) – Database & Testing
* **Ruchitha** (`@ruchithacse26`) – UI/UX & Documentation



