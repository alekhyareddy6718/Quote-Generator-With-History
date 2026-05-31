# AuraQuote - Quote Generator with History

A complete, premium, full-stack web application that fetches random quotes from a public API, displays them with beautiful styling, logs them into an SQLite database, tracks a paginated history list, supports real-time searches, features a statistics dashboard, allows secure deletion capabilities, and provides a CSV export download.

---

## 🌟 Key Features

1. **Random Quote Engine**
   - Fetches dynamic content from the public Quotable API.
   - Robust offline backup: Serves fallback quotes from an internal curated library when internet/API servers are unreachable.
   - Implements beautiful loader overlays and source status badges.

2. **Persistent Quote Archive**
   - Automatically stores every generated quote's text, author, and timestamp.
   - Powered by SQLite with zero configurations or initialization scripts required.

3. **History Archive**
   - Displays all logged quotes sorted by the latest additions first.
   - Fluid pagination support displaying 10 rows per page.
   - Full-text search and filters (search by author, quote text, or both).

4. **Statistics Dashboard**
   - Real-time widgets computing total items, unique authors, most active author, and items generated today.
   - Includes a simplified table highlighting the 5 most recent records.

5. **Advanced Controls & Interactions**
   - Light/Dark mode toggler with state persistence across pages.
   - Native Bootstrap Toast feedback notifications.
   - Copy-to-clipboard utilities and instant share-to-Twitter intent links.
   - Deletion capabilities (individual item deleting and full database wipe controls) with custom security confirmation modal dialogs.
   - Instant CSV Exporter returning standard Excel-compatible sheets.

---

## 🛠️ Technology Stack

- **Backend**: Python 3, Flask
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript (ES6+), Bootstrap 5, Bootstrap Icons
- **Fonts**: Google Fonts (Inter, Playfair Display)
- **API Utilities**: Requests

---

## 📁 Project Directory Structure

```text
QuoteGenerator/
│
├── app.py                # Flask application entry point, routes, fallback and error handling
├── database.py           # SQLite context connection handlers, CRUD routines, stats SQL calculations
├── requirements.txt      # Python dependencies list
├── README.md             # Setup and detailed usage guide
├── quotes.db             # SQLite Database (generated automatically on first run)
│
├── templates/            # Jinja2 Layout and views
│   ├── base.html         # Main structure, navbar, theme configs, alerts, toasts, custom JS/CSS links
│   ├── index.html        # Home view showing interactive quote card generator
│   ├── history.html      # History logs view with filter panels, tables, pagination, and delete modals
│   └── stats.html        # Analytics view compiling calculations in metric cards
│
└── static/               # Client-side static resources
    ├── css/
    │   └── style.css     # CSS customization overriding Bootstrap: palettes, HSL variables, transitions
    │
    └── js/
        └── main.js       # Dynamic AJAX requests, copy utilities, confirmation modals, theme selectors
```

---

## ⚙️ Installation & Getting Started

### Prerequisites

Make sure you have **Python 3.7+** and **pip** installed on your system.

### Steps to Run the Project

1. **Navigate to the Project Folder**
   Open your command prompt, terminal, or powershell and make sure you are in the `QuoteGenerator` directory.

2. **Install Dependencies**
   Run the following command to download and install all necessary Python packages:
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the Flask Application Server**
   Start the application server by executing:
   ```bash
   python app.py
   ```

4. **Access the Web App**
   Open your web browser of choice and go to:
   ```text
   http://127.0.0.1:5000
   ```

---

## 📚 API and Route Documentation

- `GET /` — Renders the interactive homepage view.
- `GET /api/quote` — Fetches quotes from external servers, commits them to the database, and returns JSON.
- `GET /api/stats` — Renders database statistics counters in JSON to power interactive homepage widgets.
- `GET /history` — Compiles the paginated history listing page.
- `GET /search` — Handles query filters and displays matching results in the history layout.
- `GET /stats` — Renders the comprehensive statistics dashboard view.
- `GET/POST /delete/<id>` — Deletes a quote by its Primary Key ID and redirects back.
- `GET/POST /delete_all` — Wipes the `quotes` table and redirects back.
- `GET /export` — Triggers a download prompt returning the quote logs compiled as a CSV file.
