"""Optional: transfer one consenting farmer's legacy local SQLite records."""
import argparse
from pathlib import Path
from dotenv import load_dotenv
from services import Store, records
from mongo_store import MongoStore, normalize_username

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--sqlite", default="storage/seedselect.sqlite3")
parser.add_argument("--old-id", required=True)
parser.add_argument("--username", required=True)
parser.add_argument("--consent", action="store_true", help="Confirm verified ownership and consent for cloud transfer.")
args = parser.parse_args()
if not args.consent:
    parser.error("Verify the farmer's identity and get consent before migration.")
source = Path(args.sqlite)
if not source.is_file():
    parser.error("SQLite file does not exist. Check the path.")
load_dotenv(Path(__file__).resolve().parent / ".env")
mongo = MongoStore()
account = mongo.accounts.find_one({"username": normalize_username(args.username), "role": "farmer"}, {"_id": 1})
if not account:
    parser.error("The verified farmer must register the target account first.")
old = Store(source)
for category in ("history", "feedback"):
    saved = skipped = 0
    for row in records(old.frame(category, args.old_id)):
        if row.get("consent") != "yes":
            skipped += 1
            continue
        expected = "observed_farmer_record" if category == "history" else "observed_farmer_feedback"
        if row.get("data_status") != expected:
            skipped += 1
            continue
        row["farmer_id"] = account["_id"]
        try:
            mongo._insert(category, row)
            saved += 1
        except ValueError:
            skipped += 1
    print(f"{category}: {saved} migrated, {skipped} skipped.")
print("The original SQLite database has not been deleted.")
