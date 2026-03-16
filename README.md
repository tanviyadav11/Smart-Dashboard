# Smart Energy Dashboard

A lightweight Flask application for monitoring energy usage of various devices. This project provides a simple web dashboard to track energy consumption, add new sensors (devices), and toggle their status.

## Features

- **Device Management**: Add new sensors/devices (e.g., Living Room Sensor, AC Sensor) and toggle their active status.
- **Energy Readings**: Log and view energy consumption data for each device.
- **RESTful APIs**: Exposes endpoints to fetch devices and energy readings dynamically.
- **Dashboard Interface**: A clean, web-based UI to visualize the data using Flask templates and JavaScript.

## Technologies Used

- **Backend**: Python, Flask
- **Database**: SQLite
- **Frontend**: HTML5, CSS, vanilla JavaScript, Jinja2 Templates

## Prerequisites

- Python 3.x
- Flask

## Installation & Setup

1. **Clone the repository** (or download the files to your local machine).

2. **Create and activate a virtual environment** (optional but recommended):
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install Flask
   ```

4. **Initialize the database**:
   Before running the application for the first time, you must initialize the SQLite database. This creates the required `devices` and `readings` tables and inserts some sample data.
   ```bash
   python app.py initdb
   ```
   *(This will create an `energy.db` file within a `data` directory.)*

5. **Run the application**:
   Start the local development server:
   ```bash
   python app.py
   ```

6. **Access the application**:
   Open a web browser and navigate to:
   - `http://127.0.0.1:5000/` – Main page to view and manage devices.
   - `http://127.0.0.1:5000/dashboard` – Dashboard view for visualizing data.

## API Endpoints

- `GET /api/devices`: Returns a JSON list of all registered devices and their status.
- `GET /api/readings`: Returns recent energy readings. Accepts optional URL parameters `device_id` and `limit` (default 50).
- `POST /add_device`: Form submittal to add a new device (requires `name`).
- `POST /toggle_device`: Form submittal to toggle a device's on/off status (requires `device_id`).
- `POST /add_reading`: Records a new energy reading. Accepts JSON or form data with `device_id` and `energy`.

## License

This project is open-source and available under the [MIT License](LICENSE).
