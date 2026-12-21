from pathlib import Path
import ast
import shutil

root = Path.cwd()
services_path = root / "services.py"
live_path = root / "agri_live.py"
js_path = root / "static" / "app.js"
for path in (services_path, live_path, js_path):
    if not path.is_file():
        raise SystemExit(f"Missing {path.name}. Run from the folder containing app.py.")

services_code = services_path.read_text(encoding="utf-8-sig")
if "SEEDSELECT_OGD_HEADERS" not in services_code:
    fn = next((n for n in ast.parse(services_code).body
               if isinstance(n, ast.FunctionDef) and n.name == "import_records"), None)
    if fn is None:
        raise SystemExit("Could not locate import_records in services.py.")
    reader = next((n for n in fn.body
                   if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "frame" for t in n.targets)
                   and isinstance(n.value, ast.Call)
                   and ast.unparse(n.value.func) == "pd.read_csv"), None)
    if reader is None:
        raise SystemExit("Could not locate CSV read in import_records.")
    lines = services_code.splitlines(keepends=True)
    fix = '''    # SEEDSELECT_OGD_HEADERS: accept encoded government CSV price columns.
    frame.columns = [str(c).strip().lower().replace("_x0020_", "_") for c in frame.columns]
    if kind == "market":
        frame = frame.rename(columns={
            "modal_price": "modal_price_inr_per_quintal",
            "min_price": "min_price_inr_per_quintal",
            "max_price": "max_price_inr_per_quintal"
        })
'''
    lines.insert(reader.end_lineno, fix)
    services_code = "".join(lines)

live_code = live_path.read_text(encoding="utf-8-sig")
if "SEEDSELECT_CSV_ONLY" not in live_code:
    fn = next((n for n in ast.parse(live_code).body
               if isinstance(n, ast.FunctionDef) and n.name == "real_analytics"), None)
    if fn is None:
        raise SystemExit("Could not locate real_analytics in agri_live.py.")
    branch = next((n for n in fn.body if isinstance(n, ast.If)
                   and ast.unparse(n.test) == "kind == 'market'"), None)
    if branch is None:
        raise SystemExit("Could not locate market analytics branch.")
    lines = live_code.splitlines(keepends=True)
    fix = '''    if kind == "market":
        # SEEDSELECT_CSV_ONLY: View trends never contacts the government API.
        result = analytics("market", state, crop, demo=False, district=district)
        result["prediction"] = None
        result["prediction_note"] = ""
        if result["series"] and callable(globals().get("forecast")):
            result["prediction"], result["prediction_note"] = forecast(result["series"], "market")
        if not result["series"]:
            result["note"] = ("No matching saved market CSV records. "
                              "Import your CSV, select Andhra Pradesh and Maize, "
                              "and leave the district blank.")
        return result
'''
    lines[branch.lineno - 1:branch.end_lineno] = [fix]
    live_code = "".join(lines)

js_code = js_path.read_text(encoding="utf-8-sig")
marker = "$('schemaLink').href='/api/template/'+fd.get('kind');"
auto = "if(fd.get('kind')==='market')$('marketForm').requestSubmit();"
if auto not in js_code and marker in js_code:
    js_code = js_code.replace(marker, marker + auto, 1)

# Validate both Python source files before writing.
compile(services_code, str(services_path), "exec")
compile(live_code, str(live_path), "exec")
for path, code in [(services_path, services_code), (live_path, live_code), (js_path, js_code)]:
    if code != path.read_text(encoding="utf-8-sig"):
        backup = path.with_name(path.name + ".before_csv_fix")
        if not backup.exists():
            shutil.copy2(path, backup)
        path.write_text(code, encoding="utf-8")
        print("Updated:", path.relative_to(root))
    else:
        print("Already ready:", path.relative_to(root))
print("CSV-only market fix installed. Restart Flask and import the original CSV.")
