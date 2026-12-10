# Residence Maintenance Request Tracker - CPUT Bellville Campus

A web app that replaces emails and phone calls for reporting residence maintenance
problems. A house parent logs in, picks a room and an item, describes the problem,
and the issue is sent to the maintenance team with a status. CPUT is used as the organisation

Built as a portfolio project. All accounts are made-up demo accounts.

## Status
- Done: login (house parent and maintenance roles), report a new issue (room, item, description, status "Sent")
- In progress: check updates on reported issues, history, and the maintenance team inbox (view issues, reply, schedule, mark fixed)

## Tools
Python (Flask), PostgreSQL, HTML/CSS

## Features so far
- Login with username, password and residence (or Maintenance Team)
- Passwords stored as hashes, never as plain text
- Role-based access: house parents and maintenance staff see different pages
- A house parent can only report issues for rooms in their own residence
- Guided reporting: choose a room (grouped by floor), choose an item, describe the problem

## How to run
1. Create a PostgreSQL database called `maintenance_tracker`
2. Run `schema.sql` in pgAdmin or psql
3. Copy `.env.example` to `.env` and fill in your database details
4. Install the libraries: `pip install -r requirements.txt`
5. Create the demo accounts: `python seed_user.py`
6. Start the app: `python app.py`, then open http://127.0.0.1:5000

## Demo logins
| Username | Password | Dropdown |
|---|---|---|
| EMathebula@cput.ac.za | demo1234 | Freedom Square 1 |
| EMkhacani@cput.ac.za | demo1234 | Freedom Square 2 |
| maint1 | demo1234 | Maintenance Team |

## Screenshots
![Login](screenshot-login.png)
![Menu](screenshot-menu.png)
![Rooms](screenshot-rooms.png)
![Objects](screenshot-objects.png)
![problems](screenshot-problems.png)
![Issue reported](screenshot-report-sent.png)
![Invalid login](screenshot-invalid-logins.png)
