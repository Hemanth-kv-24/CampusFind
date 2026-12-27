# CampusFind — DSA-Based Lost & Found System

**Chanakya University, Bangalore — School of Engineering**  
V Semester, B.Tech. (2026–27) | Data Structures and Algorithms Mini-Project  
Submitted by: Hemanth Kumar K V (`24UG00314`)

## Overview
CampusFind is a web application built with **Python (Flask)**, **SQLite**, and custom from-scratch data structures and algorithms to manage lost and found campus items.

## Features (F1–F7)
- **F1: Report Lost & Found Items** — Singly Linked List for active records (add, view, delete)
- **F2: Search Items** — Linear Search and Hash Table with separate chaining (handles collisions & missing keys)
- **F3: Sort Items** — Bubble Sort and Insertion Sort compared side-by-side on name/date
- **F4: Match Suggestions** — Category-indexed Hash Table + rule-based matching (name overlap, location, date)
- **F5: Claim Queue** — FIFO Queue for pending claims with approve/reject verification
- **F6: Undo Deletions** — LIFO Stack to restore recently deleted records and rebuild indexes
- **F7: Performance Comparison** — Benchmarks for N = 50, 100, and 500 records

## Local Setup
```bash
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate # Mac/Linux
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

## Live Deployment (Render)
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`
- Live URL: *(Paste your Render URL here after deploying)*
