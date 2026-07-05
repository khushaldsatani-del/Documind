import os
import time

CHART_DIR = "generated_charts"


def cleanup_old_charts(max_age_hours: int = 24):
    if not os.path.exists(CHART_DIR):
        return 0

    now = time.time()
    max_age_seconds = max_age_hours * 60 * 60
    deleted_count = 0

    for filename in os.listdir(CHART_DIR):
        if not filename.lower().endswith(".png"):
            continue

        file_path = os.path.join(CHART_DIR, filename)

        if not os.path.isfile(file_path):
            continue

        file_age = now - os.path.getmtime(file_path)

        if file_age > max_age_seconds:
            os.remove(file_path)
            deleted_count += 1

    return deleted_count