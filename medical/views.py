import csv
from pathlib import Path
from urllib.parse import quote_plus
from django.conf import settings
from django.shortcuts import render
from django.utils.html import escape


CSV_PATH = Path(settings.BASE_DIR) / 'medical' / 'hospitals_final .csv'


def _load_hospitals():
    rows = []
    with CSV_PATH.open(newline='', encoding='cp1252') as f:
        reader = csv.DictReader(f)
        for raw in reader:
            cleaned = {
                (k or '').strip().replace('\n', ''): (v or '').strip()
                for k, v in raw.items()
                if k is not None
            }
            hospital = cleaned.get('HOSPITAL', '')
            place = cleaned.get('PLACE', '')
            department = cleaned.get('DEPARTMENT', '') or 'Not Available'
            if hospital:
                rows.append({
                    'HOSPITAL': hospital,
                    'PLACE': place,
                    'DEPARTMENT': department,
                })
    return rows


hospitals_data = _load_hospitals()


def recommend_hospitals(department, location):
    dept_q = (department or '').strip().lower()
    loc_q = (location or '').strip().lower()
    return [
        row for row in hospitals_data
        if dept_q in row['DEPARTMENT'].lower() and loc_q in row['PLACE'].lower()
    ]


def home(request):
    return render(request, "home.html")


def about(request):
    return render(request, "about.html")


def depart(request):
    return render(request, "depart.html")


def contact(request):
    return render(request, "contact.html")


def location(request):
    results = None
    if request.method == 'POST':
        department = (request.POST.get('department') or '').strip()
        loc = (request.POST.get('location') or '').strip()

        if loc.lower() not in ['thodupuzha', 'muvattupuzha']:
            results = "<p>Invalid location. Please enter either 'Thodupuzha' or 'Muvattupuzha'.</p>"
        elif not department:
            results = "<p>Please enter a department name.</p>"
        else:
            matches = recommend_hospitals(department, loc)
            if matches:
                rows_html = []
                for m in matches:
                    maps_url = f"https://www.google.com/maps/search/?api=1&query={quote_plus(m['HOSPITAL'] + ', ' + m['PLACE'])}"
                    rows_html.append(
                        f"<tr>"
                        f"<td>{escape(m['HOSPITAL'])}</td>"
                        f"<td>{escape(m['PLACE'])}</td>"
                        f"<td><a href=\"{escape(maps_url)}\" target=\"_blank\" rel=\"noopener noreferrer\">View Hospital</a></td>"
                        f"</tr>"
                    )
                results = (
                    "<table><thead><tr><th>HOSPITAL</th><th>PLACE</th><th>LINK</th></tr></thead>"
                    f"<tbody>{''.join(rows_html)}</tbody></table>"
                )
            else:
                results = f"<p>No hospitals found with the department '{escape(department)}' in {escape(loc)}.</p>"

    return render(request, "location.html", {'results': results})