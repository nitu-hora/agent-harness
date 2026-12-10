import sqlite3
import time

DB = "traces.db"

def setup():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS steps (
        run_id TEXT, step_no INTEGER, thought TEXT, tool TEXT,
        args TEXT, result TEXT, latency_ms INTEGER, tokens INTEGER)""")
    con.commit()
    con.close()

import uuid

def new_run_id():
    return time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]

def log_step(run_id, step_no, thought, tool, args, result, latency_ms, tokens):
    con = sqlite3.connect(DB)
    con.execute("INSERT INTO steps VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (run_id, step_no, thought, tool, args, result, latency_ms, tokens))
    con.commit()
    con.close()

def print_trace(run_id):
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT step_no, tool, args, result, latency_ms, tokens, thought "
        "FROM steps WHERE run_id = ? ORDER BY step_no", (run_id,)).fetchall()
    con.close()
    for step_no, tool, args, result, latency_ms, tokens, thought in rows:
        print(f"step {step_no} | {tool} {args} -> {result} | {latency_ms} ms | {tokens} tokens")
        if thought:
            print("   thought:", thought)


