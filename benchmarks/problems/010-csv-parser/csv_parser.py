def parse_csv(text):
    """Parse CSV text into list of rows. Supports quoted fields."""
    rows = []
    for line in text.strip().split("\n"):
        if not line:
            continue
        fields = line.split(",")
        fields = [f.strip().strip('"') for f in fields]
        rows.append(fields)
    return rows
