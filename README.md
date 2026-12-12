# Portfolio Builder

A Flask web application that helps a student build a professional portfolio
(profile and projects), checks that it is complete, and publishes it as one
shareable link. The owner decides who can open the link: **everyone**, **only
people with an access code**, or **nobody for now** (hidden).

**COMP 417 – Enterprise Application Development · Mini-Project (Web track)**
Python · Flask · Jinja · SQLite (Python DB-API `sqlite3`)

---

## 1. Problem and users

**Problem.** Students apply for internships, jobs and courses, but their
information and projects are spread across files, GitHub and messages. They need
one tidy page they can update and share.

**Target users.**
* **Portfolio owner** (a student): enters their profile and projects, then publishes.
* **Visitor** (an employer or instructor): opens the public link and reads the portfolio.

**Checkable expected outcomes.**

| # | Expected outcome | How to check it |
|---|------------------|-----------------|
| 1 | The owner can save and update a profile. | Profile page: save, then reload and see the saved values. |
| 2 | The owner can add, view, edit and delete projects. | Projects page. |
| 3 | Invalid input is rejected with a clear message next to the field. | Enter year `1995` or email `abc`. |
| 4 | The portfolio is published only when it is complete. | Publish page with an empty database: rejected. |
| 5 | A complete portfolio gets a public link that shows its profile and projects. | Publish, then open the link. |
| 6 | The data is kept after the app is restarted. | Stop the server (`Ctrl+C`), start it again. |
| 7 | The owner controls who can open the link: public, private with an access code, or hidden. | Publish page → *Who can open the link?* → open the link in another browser. |

---

## 2. Scope (mapped to the mini-project guidelines)

| Guideline requirement | Where it is in this project |
|-----------------------|-----------------------------|
| Two related entities with PK and FK | `profile` 1 → many `projects` (`projects.profile_id` FK). Defined in `models.py`. |
| One complete CRUD workflow | Projects: create, read, update and delete (`projects_routes.py`). |
| Persistent results after restart | SQLite file `portfolio.db`. |
| Business operation beyond CRUD | **Publish portfolio** and **control who can open it** (rules R1–R6, section 7), in `business_logic.py`. |
| Validation and errors | `validation.py` checks required fields, lengths, email, URL, **type** (year is a whole number) and **range** (year 2000 to this year). Missing records give a "not found" message. A database failure shows a safe error page. |
| Commit and rollback | `database.transaction()` commits on success and rolls back on any failure. Each business operation is one transaction. |
| Layered solution | Interface (`*_routes.py`, `templates/`), rules (`business_logic.py`, `validation.py`), persistence (`database.py`, `models.py`). See section 8. |
| Security for Week 12 | Section 10. |

Intentionally **not** included (as the guidelines allow): user accounts/login,
sessions beyond flash messages, a CSRF token library, cloud hosting.
The app has one owner and runs locally.

---

## 3. Requirements

* **Python 3.11** (tested). Also tested with Python 3.13.
* The packages in `requirements.txt` (Flask 3.1.3, tested).
* No internet connection is needed to run the app. The icons (Font Awesome Free) and
  the font (Plus Jakarta Sans) are stored in `static/vendor/` with their licences.

---

## 4. Installation and run

Extract the ZIP, then open a terminal **in the folder that contains `app.py`**.
In VS Code: *File → Open Folder* and choose that folder, then *Terminal → New Terminal*.

### Windows (PowerShell, the default VS Code terminal)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

If activation fails with *"running scripts is disabled on this system"*, run this
once in the same terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

### Windows (Command Prompt)

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000/** in a browser. Stop the server with `Ctrl+C`.

The command `flask --app app run` also works. Add `--debug` while developing.

---

## 5. Database initialization

* The database file `portfolio.db` and its tables are **created automatically**
  the first time the app starts (`database.init_db()` runs the schema in `models.py`).
* To load **synthetic sample data** (a fictional student and three projects):

  ```
  python seed.py
  ```

  If the database already has data, nothing is changed.
* To **delete everything** and reload the sample data:

  ```
  python seed.py --reset
  ```

* To **delete everything** and start empty:

  ```
  python seed.py --empty
  ```

  Stop the server before resetting, then start it again.

---

## 6. Core usage

1. **Profile**: enter full name, major, email and a short bio, then *Save profile*.
2. **Projects**: *Add project* (name, description, year, technologies, link).
   Each card has *Edit* and *Delete* (delete asks for confirmation).
3. **Publish**: the checklist shows what is missing. *Publish my portfolio* creates
   the link (public at first). *Copy* copies it; *Open my link* opens it.
4. **Who can open the link?** Choose one and press *Save choice*:
   * **Public** – anyone with the link.
   * **Private with a code** – a 6-character access code appears (for example
     `K7M4QP`). Send the link and the code to the people you choose. *New code*
     replaces it, and the old code stops working.
   * **Hidden** – the link is kept, but visitors see "This portfolio is private
     right now". Choose *Public* again to reopen the same link.
5. **Unpublish & delete link** removes the link completely. Publishing again
   creates a new one.

---

## 7. Business operation: publish and share the portfolio

| Rule | Accepted case | Rejected case (rule violation) |
|------|---------------|--------------------------------|
| **R1** A portfolio can be published only when the profile is complete and there is at least one project. | Profile + 1 project → *Publish* → message "Your portfolio is published", a random link such as `/portfolio/a93DkCwzrFo` is stored and works. | Empty database → *Publish* → "Publishing was rejected. Complete your personal profile. Add at least one project." Nothing is saved. |
| **R2** Publishing again keeps the same link. | *Publish* twice → same link. | – |
| **R3** A published portfolio must keep at least one project. | Two projects, published → delete one → deleted. | One project, published → *Delete* → "Your portfolio is published and must keep at least one project…". The project stays. |
| **R4** A project belongs to a profile, so the profile must exist first. | Profile saved → add project → saved. | No profile → *Add Project* → sent to the profile page with "Please create your profile before adding projects." |
| **R5** Only a published portfolio can change who opens it, and only to *public*, *code* or *hidden*. | Published → choose *Private with a code* → code created and shown. | Not published, or any other value → "Publish your portfolio first…" / "Please choose who can open your portfolio." |
| **R6** A private link opens only with the right access code; a new code cancels the old one. | Visitor enters the code (upper or lower case, spaces ignored) → portfolio shown. | Wrong or old code → "That code is not correct" (HTTP 403) and nothing of the portfolio is shown. Hidden link → "This portfolio is private right now" (403). |
| **Unpublish** | Published → *Unpublish* → the old link now shows "Page not found" (404). | Not published → "Your portfolio is not published." |

**Demo script (about 3 minutes, starts from an empty database):**

1. `python seed.py --empty`, then `python app.py`.
2. *Publish* → **rejected** (R1): profile and project are missing.
3. Open *Projects* → it asks for the profile first (R4). Visiting `/projects/add` directly is **rejected** with a message.
4. Save the profile with email `abc` → error under the field. Fix it → saved.
5. Add a project with year `1995` → error under the field. Use `2025` → saved.
6. *Publish* → **accepted**: a public link appears. Open it.
7. Delete the only project → **rejected** (R3). Edit the project → updated on the public page.
8. Choose **Private with a code** → *Save choice*. Open the link in a private
   browser window: enter `WRONG1` → **rejected** (R6). Enter the real code → **accepted**.
9. *New code* → the old code is now rejected. Choose **Hidden** → the link shows
   "private right now". Choose **Public** → it opens again.
10. *Unpublish & delete link* → the old link shows 404. Now the project can be deleted.
11. Stop the server (`Ctrl+C`) and start it again → the data is still there.

To show a full portfolio quickly instead, run `python seed.py --reset`.

---

## 8. Architecture and data model

![Architecture](docs/architecture.png)

![Data model](docs/data_model.png)

* **Interface layer** – `portfolio_routes.py`, `profile_routes.py`,
  `projects_routes.py`, `app.py`, `templates/`, `static/`.
  Reads the request, calls the rules, chooses the page or redirect. No SQL here.
* **Business rules** – `validation.py` (input checks) and
  `business_logic.py` (rules R1–R4, transaction boundaries).
* **Persistence** – `database.py` (all SQL, transactions) and `models.py` (schema).

---

## 9. Validation and error handling

* **Server-side validation** for every form (the forms use `novalidate`, so the
  server's messages are always visible). Errors appear **under each field**, and the
  values the user typed are kept.
* **Post/Redirect/Get**: after a successful POST the app redirects, so refreshing
  does not submit the form again.
* **Missing records** (e.g. `/projects/edit/999`) → "Project not found" message.
* **Database failure** → the transaction is rolled back and a friendly
  "Database problem" page is shown (HTTP 500). Technical details go to the server
  log only.
* **Unknown pages and links** → friendly 404 page.

**Routes**

| Method | URL | What it does |
|--------|-----|--------------|
| GET | `/` | Home page with the portfolio status |
| GET, POST | `/profile` | Show / save the profile |
| GET | `/projects` | List projects |
| GET, POST | `/projects/add` | Add a project |
| GET, POST | `/projects/edit/<id>` | Edit a project |
| POST | `/projects/delete/<id>` | Delete a project |
| GET, POST | `/publish` | Checklist / publish |
| POST | `/publish/visibility` | Public, private with a code, or hidden |
| POST | `/publish/new-code` | Replace the access code |
| POST | `/unpublish` | Delete the link |
| GET, POST | `/portfolio/<slug>` | The visitor's page (POST sends the access code) |

---

## 10. Security

* **Parameterized SQL** – every query uses `?` placeholders. No user input is
  joined into SQL text.
* **Output escaping** – Jinja auto-escaping is kept (no `|safe`), so HTML or
  scripts typed into a form are shown as text.
* **POST for every change** – save, add, edit, delete, publish and unpublish use
  POST. Delete and unpublish also ask for confirmation.
* **Safe links** – project links must start with `http://` or `https://`
  (blocks `javascript:` links). External links use `rel="noopener noreferrer"`.
* **Unguessable public links** – `secrets.token_urlsafe()`.
* **Access codes** – 6 characters chosen with `secrets` from 32 easy-to-read
  letters and digits (about one billion combinations). Visitors send the code with
  POST, so it never appears in the address bar or browser history, and it is
  compared with `secrets.compare_digest`. A wrong code shows nothing of the
  portfolio. The code is stored as text because the owner must be able to read it
  and share it: it is a share code, not an account password. A real deployment
  would also limit the number of attempts.
* **No secrets in the code** – `SECRET_KEY` comes from the environment variable
  `PORTFOLIO_SECRET_KEY`. If it is not set, a random key is generated at start-up.
* **Debugger off by default** – it is only enabled when `FLASK_DEBUG=1`. The app
  listens on `127.0.0.1` only.
* **Synthetic data only** – `seed.py` uses a fictional person.
* **CSRF (explained, not implemented)** – POST alone is **not** CSRF protection:
  another website could still make the browser send a hidden POST form to these
  routes. Protection belongs on every route that changes data (`/profile` POST,
  `/projects/add`, `/projects/edit/<id>`, `/projects/delete/<id>`, `/publish` POST,
  `/unpublish`): each form would carry a secret per-session token that the server
  checks before changing anything (for example with Flask-WTF's `CSRFProtect`).
  Token implementation is taught after Week 12, so it is not part of this version.

---

## 11. Tests

No test framework is required. Each file uses plain `assert` statements:

```
python test_validation.py
python test_business_logic.py
```

They use a temporary database, so `portfolio.db` is not changed. They cover the
validation rules, the full CRUD workflow, rules R1–R6 (accepted and rejected),
the private and hidden links, rollback after a failure, a simulated database
failure, POST-only changes, HTML escaping and persistence after restarting the app.

---

## 12. Configuration (optional)

| Variable | Purpose | Default |
|----------|---------|---------|
| `PORTFOLIO_SECRET_KEY` | Signs the cookie used by flash messages | random key at each start |
| `PORTFOLIO_DATABASE` | Path of the SQLite file | `portfolio.db` in this folder |
| `FLASK_DEBUG` | `1` enables the debugger (development only) | off |

PowerShell example: `$env:PORTFOLIO_SECRET_KEY = "put-a-long-random-value-here"`

---

## 13. Project structure

```text
Portfolio_Builder/
├── app.py                 create_app(), blueprints, error pages
├── config.py              settings from environment variables
├── portfolio_routes.py    home, publish, visibility, access code, public link
├── profile_routes.py      profile form
├── projects_routes.py     project CRUD
├── business_logic.py      business rules and transactions
├── validation.py          server-side input validation
├── database.py            SQLite access (all SQL)
├── models.py              table definitions
├── seed.py                synthetic sample data
├── test_validation.py     validation checks
├── test_business_logic.py rules, transactions and routes checks
├── requirements.txt
├── templates/             base.html, _macros.html, home, profile, projects,
│                          add_project, publish, public_portfolio,
│                          portfolio_private, error
├── static/                css/, js/, vendor/ (icons and font, stored locally)
├── docs/                  architecture.png, data_model.png
└── TEAM_STATEMENT.md      team members and contributions
```

---

## 14. Team

See [TEAM_STATEMENT.md](TEAM_STATEMENT.md) for names, IDs, contributions and the
AI-assistance acknowledgement.
