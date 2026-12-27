from dsa_engine import ItemRecord

def generate_50_records():
    templates = [
        ("Student ID Card", "ID Card", "Library"),
        ("Black Leather Wallet", "Wallet", "Canteen"),
        ("Blue Milton Bottle", "Water Bottle", "Block A"),
        ("Boat Earbuds", "Electronics", "Auditorium"),
        ("HP Laptop Charger", "Electronics", "CS Lab 2"),
        ("DSA Textbook", "Books", "Library"),
        ("Bike Keys", "Keys", "Parking Lot"),
        ("Scientific Calculator", "Electronics", "Exam Hall 1"),
        ("Specs Case", "Accessories", "Cafeteria"),
        ("Umbrella Black", "Accessories", "Main Gate"),
    ]
    records = []
    for i in range(1, 51):
        name, cat, loc = templates[(i - 1) % len(templates)]
        rtype = "lost" if i % 2 == 1 else "found"
        day = (i % 20) + 1
        records.append(ItemRecord(
            item_id=f"CF{i:03d}",
            name=name,
            category=cat,
            description=f"Synthetic {rtype} record for {name} near {loc}.",
            location=loc,
            date=f"2026-12-{day:02d}",
            report_type=rtype,
            status="active"
        ))
    return records
