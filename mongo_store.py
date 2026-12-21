"""Central MongoDB persistence for SeedSelect. All record reads are account-scoped."""
import hashlib
import json
import os
import re
import time
import uuid
from datetime import datetime, timezone, timedelta

import pandas as pd
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import DuplicateKeyError
from werkzeug.security import generate_password_hash, check_password_hash
from services import Store, IMPORTS

EXPERIENCE_LEVELS = {
    "new": "New farmer / just starting",
    "under_1": "Less than 1 year",
    "1_3": "1–3 years",
    "4_10": "4–10 years",
    "11_plus": "11 years or more",
}
COLLECTIONS = {"history": "harvest_history", "feedback": "farmer_feedback"}
FIELDS = {
    "history": ["season_record_id","farmer_id","state","city","year","season","soil_type",
                "crop","crop_variety","area_ha","water_supply","harvest_kg","outcome",
                "consent","data_status","created_at"],
    "feedback": ["feedback_id","farmer_id","state","soil_type","season","recommended_crop",
                 "recommended_variety","adopted","rating_1_to_5","observed_outcome",
                 "feedback_text","created_at","consent","data_status"],
}


def now():
    return datetime.now(timezone.utc)


def normalize_username(value):
    user = str(value or "").strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9_.-]{2,29}", user):
        raise ValueError("Username must contain 3–30 letters, digits, dots, underscores or hyphens.")
    return user


def validate_password(password):
    if not isinstance(password, str) or not 10 <= len(password) <= 128 or password.startswith("REPLACE_WITH_"):
        raise ValueError("Use a password of 10–128 characters.")
    return password


def validate_experience(value):
    if value not in EXPERIENCE_LEVELS:
        raise ValueError("Choose your farming experience from the dropdown.")
    return value


class MongoStore(Store):
    """Reuse the project's consent/validation and historical ranking logic."""
    def __init__(self, database=None):
        if database is None:
            uri = os.getenv("MONGODB_URI", "").strip()
            if not uri:
                raise RuntimeError("Set MONGODB_URI in .env or hosting environment variables.")
            db_name = os.getenv("MONGODB_DB", "seedselect").strip()
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,63}", db_name):
                raise RuntimeError("Invalid MONGODB_DB name.")
            self.client = MongoClient(uri, appname="SeedSelect",
                                      serverSelectionTimeoutMS=10000, connectTimeoutMS=10000)
            self.client.admin.command("ping")
            self.db = self.client[db_name]
        else:
            self.db = database
        self.accounts = self.db["farmer_profiles"]
        self.accounts.create_index("username", unique=True)
        for table, name in COLLECTIONS.items():
            self.db[name].create_index([("farmer_id", 1), ("created_at", -1)])
            self.db[name].create_index([("farmer_id", 1), ("fingerprint", 1)],
                                       unique=True, sparse=True)
            key = "season_record_id" if table == "history" else "feedback_id"
            self.db[name].create_index(key, unique=True)
        self.limits = self.db["login_limits"]
        self.limits.create_index("expires_at", expireAfterSeconds=0)

    def create_account(self, username, password, experience, role="farmer"):
        username = normalize_username(username)
        validate_password(password)
        validate_experience(experience)
        if role not in ("farmer", "admin"):
            raise ValueError("Invalid account role.")
        doc = {"_id": uuid.uuid4().hex, "username": username,
               "password_hash": generate_password_hash(password),
               "experience": experience, "role": role, "created_at": now().isoformat()}
        try:
            self.accounts.insert_one(doc)
        except DuplicateKeyError:
            raise ValueError("That username is already in use.")
        return self.account(doc["_id"])

    def bootstrap_admin(self, username, password):
        if not username and not password:
            return
        if not username or not password:
            raise RuntimeError("Set both ADMIN_USERNAME and ADMIN_PASSWORD or neither.")
        username = normalize_username(username)
        existing = self.accounts.find_one({"username": username})
        if existing:
            if existing.get("role") != "admin":
                raise RuntimeError("ADMIN_USERNAME conflicts with an existing farmer account.")
            return  # Do not reset an existing administrator's password on redeploy.
        try:
            self.create_account(username, password, "new", role="admin")
        except ValueError:
            existing = self.accounts.find_one({"username": username})
            if not existing or existing.get("role") != "admin":
                raise

    def account(self, farmer_id):
        if not isinstance(farmer_id, str) or not re.fullmatch(r"[0-9a-f]{32}", farmer_id):
            return None
        return self.accounts.find_one({"_id": farmer_id}, {"password_hash": 0})

    def allow_attempt(self, name, identity, maximum, seconds=600):
        # Bounded per-identity counters shared across application instances.
        bucket = int(time.time() // seconds)
        hashed = hashlib.sha256(str(identity).encode("utf-8")).hexdigest()
        item = self.limits.find_one_and_update(
            {"_id": f"{name}:{hashed}:{bucket}"},
            {"$inc": {"count": 1}, "$setOnInsert": {
                "expires_at": now() + timedelta(seconds=seconds * 2)}},
            upsert=True, return_document=ReturnDocument.AFTER)
        return item["count"] <= maximum

    def authenticate(self, username, password):
        try:
            name = normalize_username(username)
        except ValueError:
            return None
        if not isinstance(password, str) or len(password) > 128:
            return None
        item = self.accounts.find_one({"username": name})
        if item and check_password_hash(item["password_hash"], password):
            return self.account(item["_id"])
        return None

    def set_experience(self, farmer_id, experience):
        experience = validate_experience(experience)
        self.accounts.update_one({"_id": farmer_id},
                                 {"$set": {"experience": experience, "updated_at": now().isoformat()}})
        return experience

    def _insert(self, table, doc):
        if table not in COLLECTIONS:
            raise ValueError("Invalid farmer collection.")
        record = dict(doc)
        # Prevent accidental repeat submissions of exactly the same observation.
        identity = {k: v for k, v in record.items()
                    if k not in ("season_record_id", "feedback_id", "created_at")}
        record["fingerprint"] = hashlib.sha256(json.dumps(
            identity, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        try:
            self.db[COLLECTIONS[table]].insert_one(record)
        except DuplicateKeyError:
            raise ValueError("This exact observation is already saved.")

    def frame(self, table, farmer_id=None):
        if table not in COLLECTIONS:
            raise ValueError("Invalid farmer collection.")
        # No unscoped read of private farmer records, even for admin account.
        if not farmer_id:
            return pd.DataFrame(columns=FIELDS[table])
        cursor = self.db[COLLECTIONS[table]].find(
            {"farmer_id": farmer_id}, {"_id": 0, "fingerprint": 0}
        ).sort("created_at", -1)
        return pd.DataFrame(list(cursor), columns=FIELDS[table])

    def count(self, table, farmer_id):
        if table not in COLLECTIONS:
            raise ValueError("Invalid farmer collection.")
        return self.db[COLLECTIONS[table]].count_documents({"farmer_id": farmer_id})

    def save_dataset(self, kind, content, rows):
        if kind not in IMPORTS:
            raise ValueError("Invalid dataset.")
        # MongoDB document size limit is 16 MiB; leave space for metadata.
        if len(content) > 14 * 1024 * 1024:
            raise ValueError("Normalized CSV is too large. Import a smaller state/date subset.")
        self.db["shared_datasets"].replace_one(
            {"_id": kind}, {"_id": kind, "csv_bytes": content,
                           "rows": int(rows), "updated_at": now().isoformat()}, upsert=True)

    def load_dataset(self, kind):
        if kind not in IMPORTS:
            raise ValueError("Invalid dataset.")
        row = self.db["shared_datasets"].find_one({"_id": kind}, {"csv_bytes": 1})
        return bytes(row["csv_bytes"]) if row else None
