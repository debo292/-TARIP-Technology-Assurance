import json
import pandas as pd

def records_to_csv(records):
    if not records: return ""
    return pd.DataFrame(records).to_csv(index=False)

def records_to_json(records):
    return json.dumps(records, indent=2, ensure_ascii=False, default=str)
