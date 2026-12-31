import sqlite3, json
from datetime import datetime, timezone
from core.config import DB_PATH

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS assessments (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          created_at TEXT NOT NULL,
          module TEXT NOT NULL,
          title TEXT NOT NULL,
          status TEXT NOT NULL,
          payload TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS risks (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          created_at TEXT NOT NULL,
          title TEXT NOT NULL,
          domain TEXT NOT NULL,
          owner TEXT,
          likelihood INTEGER NOT NULL,
          impact INTEGER NOT NULL,
          control_effectiveness INTEGER NOT NULL,
          inherent_score INTEGER NOT NULL,
          residual_score INTEGER NOT NULL,
          treatment TEXT NOT NULL,
          status TEXT NOT NULL,
          notes TEXT
        );
        CREATE TABLE IF NOT EXISTS ai_systems (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          created_at TEXT NOT NULL,
          name TEXT NOT NULL,
          owner TEXT NOT NULL,
          purpose TEXT NOT NULL,
          use_case TEXT NOT NULL,
          data_sensitivity TEXT NOT NULL,
          autonomy TEXT NOT NULL,
          impact INTEGER NOT NULL,
          exposure INTEGER NOT NULL,
          risk_score INTEGER NOT NULL,
          tier TEXT NOT NULL,
          status TEXT NOT NULL,
          controls TEXT NOT NULL
        );
        """)

def save_assessment(module, title, status, payload):
    with connect() as con:
        cur = con.execute(
            "INSERT INTO assessments(created_at,module,title,status,payload) VALUES(?,?,?,?,?)",
            (datetime.now(timezone.utc).isoformat(), module, title, status, json.dumps(payload, ensure_ascii=False))
        )
        return cur.lastrowid

def list_assessments(limit=500):
    with connect() as con:
        rows = con.execute("SELECT * FROM assessments ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]

def save_risk(data):
    with connect() as con:
        cur = con.execute("""INSERT INTO risks(created_at,title,domain,owner,likelihood,impact,control_effectiveness,
        inherent_score,residual_score,treatment,status,notes) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
        (datetime.now(timezone.utc).isoformat(), data["title"], data["domain"], data["owner"],
         data["likelihood"], data["impact"], data["control_effectiveness"], data["inherent_score"],
         data["residual_score"], data["treatment"], data["status"], data["notes"]))
        return cur.lastrowid

def list_risks():
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT * FROM risks ORDER BY id DESC").fetchall()]

def save_ai_system(data):
    with connect() as con:
        cur = con.execute("""INSERT INTO ai_systems(created_at,name,owner,purpose,use_case,data_sensitivity,autonomy,
        impact,exposure,risk_score,tier,status,controls) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (datetime.now(timezone.utc).isoformat(), data["name"], data["owner"], data["purpose"], data["use_case"],
         data["data_sensitivity"], data["autonomy"], data["impact"], data["exposure"], data["risk_score"],
         data["tier"], data["status"], json.dumps(data["controls"])))
        return cur.lastrowid

def list_ai_systems():
    with connect() as con:
        rows = con.execute("SELECT * FROM ai_systems ORDER BY id DESC").fetchall()
        out=[]
        for row in rows:
            item=dict(row); item["controls"]=json.loads(item["controls"]); out.append(item)
        return out
