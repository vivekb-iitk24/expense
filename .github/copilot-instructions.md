# Spendly Repository Instructions

## Commands

- Create or reuse the virtual environment:
  - `python3 -m venv venv`
  - `source venv/bin/activate`
- Install dependencies: `python -m pip install -r requirements.txt`
- Run the app: `python app.py`
  - The development server listens on `http://localhost:5001`.
- Run the test suite: `python -m pytest`
- Run one test file: `python -m pytest tests/test_example.py`
- Run one test function: `python -m pytest tests/test_example.py::test_landing_page`
- There is currently no build, bundling, lint, or formatting command.

## Architecture

- `app.py` is the Flask application entry point and currently owns all routes.
- Implemented routes render Jinja templates: `/`, `/register`, and `/login`.
- `/logout`, `/profile`, `/expenses/add`, `/expenses/<int:id>/edit`, and `/expenses/<int:id>/delete` are placeholders that return instructional text rather than real pages.
- `templates/base.html` provides the shared navigation, `<main>` content block, footer, stylesheet, and JavaScript loading. Page templates extend it and override `title` and `content`.
- Static assets are served by Flask from `static/css/style.css` and `static/js/main.js`.
- `database/db.py` is a scaffold for SQLite setup. Future database code should remain under `database/`; `expense_tracker.db` is gitignored and will be runtime state.
- The dependencies are Flask, Werkzeug, pytest, and pytest-flask.

## Conventions

- Use `@app.route(...)` in `app.py` and render templates with `render_template(...)`.
- Generate application URLs through `url_for(...)`, especially in templates, rather than hardcoding route paths.
- Extend `templates/base.html` for standard pages and use `{% block head %}`, `{% block content %}`, and `{% block scripts %}` for page-specific additions.
- Authentication form templates post to `/register` and `/login` as defined by their `<form>` elements.
- Preserve the existing Spendly visual system: CSS custom properties in `:root`, the DM Serif Display/DM Sans fonts, reusable section/component class names, and responsive rules in `static/css/style.css`.
- The current UI uses Indian rupee formatting and expense-tracker copy; keep labels and sample amounts consistent with that context.
