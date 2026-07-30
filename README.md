# Sawari Hisab

Sawari Hisab is a simple ride-accounting app for vehicle riders and drivers. It helps riders record trips, fares, expenses, and savings in a local-language friendly way.

The app currently uses:

- Streamlit for the user interface
- SQLite for local ride records
- Groq LLM for extracting ride details from natural language text
- Pandas for displaying records and charts

## Features

- Add ride entries by writing trip details in natural language
- Add ride entries manually
- Store pickup location, drop location, fare, and expenses
- View all saved ride records in a table
- Edit existing records
- Delete records
- See total rides, total earnings, total expenses, and savings
- Track fare, expense, and profit changes with graphs

## Screenshots

Place app screenshots inside `screenshots/` and use these slots to show the product flow.

**Overview**

<img width="1472" height="228" alt="image" src="https://github.com/user-attachments/assets/bb94598f-3d18-41ff-8499-11d97fb2fc25" />
<br><br>

**New Entry**

<img width="1740" height="672" alt="image" src="https://github.com/user-attachments/assets/7429bd69-9316-4f64-b2bd-6554bb899977" />
<br><br>

**Records**

<img width="1720" height="557" alt="image" src="https://github.com/user-attachments/assets/196e60c6-af35-4f15-85bd-b78eb055ef37" />
<br><br>

**Growth**

<img width="1747" height="478" alt="image" src="https://github.com/user-attachments/assets/2bc76414-a5d6-4d23-984b-05f8723d55f0" />
<img width="1716" height="406" alt="image" src="https://github.com/user-attachments/assets/32ec5d63-13ee-4279-b71a-3237919a9983" />
<br><br>

## Project Structure

```text
.
|-- streamlit_app.py   # Main Streamlit user interface
|-- service.py         # Ride parsing, Groq call, and database insert logic
|-- llm.py             # Groq client setup
|-- schema.py          # Pydantic request/response schemas
|-- db.py              # SQLite table creation helper
|-- init.py            # Database connection helper
|-- pyproject.toml     # Project metadata and dependencies
`-- README.md
```

## Requirements

- Python 3.14 or newer
- A Groq API key for AI-based text extraction

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -e .
```

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

## Run The Streamlit App

```bash
python -m streamlit run streamlit_app.py
```

Open the app in your browser:

```text
http://localhost:8501
```

## How To Use

### Add Entry With AI

Go to **Nayi Entry** and write one ride per line:

```text
Bhajanpura to Kishan Ganj fare 180 raste mai CNG 100
Kishan Ganj to Karol Bagh fare 20 each sawari and do log the rickshaw mai
```

Then click **AI se entry banao**.

The app sends each line to Groq and extracts:

- Pickup
- Drop
- Fare
- Miscellaneous expense

### Add Entry Manually

Use the manual form if you already know the pickup, drop, fare, and expense values.

### Manage Records

Open **Record Sambhale** to:

- View all entries
- Select an entry by ID
- Update pickup, drop, fare, or expense
- Delete an entry

### View Growth

Open **Growth Graph** to see:

- Fare trend
- Expense trend
- Profit/savings trend

## Example Complex Entry

```text
Shirdi to Nasik ek trip karwai customer ko aur maine unhe total fare bataya 2000 rupees, unhone bola kuch discount do bhaiya, maine bola 10 percent de dunga. Raste mai customer ke sath lunch kar liya aur 275 restaurant wale ko diye. Baad me customer ne 265 diye aur maine 14 rupees wapas kar diye.
```

For complex money movement like temporary payments, reimbursements, discounts, and refunds, the current database only stores final fare and miscellaneous expense. You may need to manually adjust the saved expense after AI extraction.

## Current Limitations

- The database has only basic fields: pickup, drop, fare, and miscellaneous expense.
- Complex cases like reimbursements, discounts, refunds, and shared expenses may need manual correction.
- AI extraction depends on Groq API availability and network access.
- `print()` output from `service.py` appears in the terminal running Streamlit, not inside the browser.

## Troubleshooting

### Groq Connection Error

If you see:

```text
AI entry save nahi hui: Connection error.
```

Check:

- Your internet connection
- Your `GROQ_API_KEY` in `.env`
- Whether Streamlit was started from the same project folder
- Whether your firewall, proxy, or environment is blocking Groq API requests

### Print Statements Not Showing

Run Streamlit in a visible terminal:

```bash
python -m streamlit run streamlit_app.py
```

Do not start it with a hidden process if you want to see debug output.

## Database

The app stores records in:

```text
rideDetails.db
```

Main table:

```sql
CREATE TABLE IF NOT EXISTS rideDetails(
    id INTEGER PRIMARY KEY,
    pickup_location TEXT,
    drop_location TEXT,
    fare FLOAT,
    miscellaneous FLOAT
);
```

## Future Improvements

- Add date and time for every ride
- Track discounts separately
- Track reimbursements separately
- Add net profit calculation for complex trips
- Add export to CSV or Excel
- Add monthly and weekly reports
- Add rider-friendly Hindi labels throughout the app
- Improve AI prompt for detailed accounting cases
