"""Local project memory and dependency tracking for Genesis."""
import argparse
import csv
import datetime
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from contextlib import closing

MARKERS = ("pyproject.toml", "requirements.txt", "package.json", "go.mod", "Cargo.toml",
           "pom.xml", "Dockerfile", "compose.yml", "compose.yaml", "Makefile",
           ".gitlab-ci.yml", ".github/workflows", "README.md")
FA = {"Project":"\u067e\u0631\u0648\u0698\u0647", "Progress":"\u067e\u06cc\u0634\u0631\u0641\u062a", "Ready":"\u0622\u0645\u0627\u062f\u0647", "Blocked":"\u0645\u0633\u062f\u0648\u062f",
      "Waiting":"\u062f\u0631 \u0627\u0646\u062a\u0638\u0627\u0631", "Done":"\u0627\u0646\u062c\u0627\u0645 \u0634\u062f\u0647", "Decisions":"\u062a\u0635\u0645\u06cc\u0645\u200c\u0647\u0627",
      "Evidence":"\u0634\u0648\u0627\u0647\u062f", "Reason":"\u062f\u0644\u06cc\u0644", "Acceptance":"\u0645\u0639\u06cc\u0627\u0631 \u067e\u0630\u06cc\u0631\u0634",
      "Owner":"\u0645\u0633\u0626\u0648\u0644", "No tasks":"\u0628\u062f\u0648\u0646 \u06a9\u0627\u0631", "Next":"\u0628\u0639\u062f\u06cc", "Review":"\u0646\u06cc\u0627\u0632\u0645\u0646\u062f \u0628\u0631\u0631\u0633\u06cc"}
SCHEMA = """
CREATE TABLE project(title TEXT, markers TEXT);
CREATE TABLE tasks(id TEXT PRIMARY KEY, title TEXT, owner TEXT, acceptance TEXT,
                   state TEXT, note TEXT);
CREATE TABLE edges(child TEXT, parent TEXT, PRIMARY KEY(child,parent));
CREATE TABLE events(seq INTEGER PRIMARY KEY, at TEXT, action TEXT, item TEXT, note TEXT);
PRAGMA user_version=1;
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def field(text):
    text = text.strip()
    if not text or len(text) > 1500 or not text.replace(chr(0x200c), "").isprintable():
        raise argparse.ArgumentTypeError("Use one line of printable text")
    return text


def parse():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path.cwd())
    p.add_argument("--lang", choices=["en","fa"], default="en")
    sub = p.add_subparsers(dest="command", required=True)
    for c in ("doctor","status","next","resume","export","report"):
        sub.add_parser(c)
    sub.add_parser("csv",help="Write a tracker-neutral task CSV to stdout")
    for c in ("new","adopt","decision") :
        sub.add_parser(c).add_argument("text",type=field)
    a = sub.add_parser("add")
    a.add_argument("id")
    a.add_argument("title",type=field)
    a.add_argument("--after",action="append",default=[])
    a.add_argument("--owner",type=field,default="unassigned")
    a.add_argument("--accept",type=field,required=True)
    for c in ("done","block","reopen"):
        cmd = sub.add_parser(c)
        cmd.add_argument("id")
        cmd.add_argument("--evidence" if c=="done" else "--reason",dest="note",type=field,required=True)
    return p.parse_args()


def log(db, action, item, note):
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    db.execute("INSERT INTO events(at,action,item,note) VALUES (?,?,?,?)",(now,action,item,note))


def change(db, a):
    cmd = a.command
    if cmd == "decision":
        log(db,cmd,None,a.text)
        return
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}",a.id),"Invalid task ID")
    states = dict(db.execute("SELECT id,state FROM tasks"))
    if cmd == "add":
        require(a.id not in states,"ID already exists")
        require(len(set(a.after))==len(a.after) and set(a.after)<=states.keys(),
                "Prerequisites must be distinct existing tasks")
        db.execute("INSERT INTO tasks VALUES (?,?,?,?,?,?)",
                   (a.id,a.title,a.owner,a.accept,"open",""))
        db.executemany("INSERT INTO edges VALUES (?,?)",[(a.id,p) for p in a.after])
        log(db,cmd,a.id,a.title)
        return
    require(a.id in states,"Unknown task")
    if cmd == "done":
        require(states[a.id]=="open","Only open tasks can be completed")
        parents = db.execute("SELECT parent FROM edges WHERE child=?",(a.id,))
        require(all(states[k]=="done" for k, in parents),"Unfinished prerequisite")
        state = "done"
    elif cmd == "block":
        require(states[a.id]=="open","Only open tasks can be blocked")
        state = "blocked"
    else:
        require(states[a.id] in ("blocked","done","review"),"Already open")
        state = "open"
        children = db.execute("""WITH RECURSIVE impacted(id) AS (
          SELECT child FROM edges WHERE parent=? UNION
          SELECT child FROM edges JOIN impacted ON edges.parent=impacted.id)
          SELECT id FROM impacted""",(a.id,)).fetchall()
        for k, in children:
            if states[k]=="done":
                note = "Recheck after reopening "+a.id
                db.execute("UPDATE tasks SET state='review',note=? WHERE id=?",(note,k))
                log(db,"review",k,note)
    db.execute("UPDATE tasks SET state=?, note=? WHERE id=?",(state,a.note,a.id))
    log(db,cmd,a.id,a.note)


def snapshot(db):
    title,markers = db.execute("SELECT title,markers FROM project").fetchone()
    rows = [dict(x) for x in db.execute("SELECT * FROM tasks ORDER BY rowid")]
    links = {x["id"]:[] for x in rows}
    for child,parent in db.execute("SELECT child,parent FROM edges ORDER BY rowid"):
        links[child].append(parent)
    done = {x["id"] for x in rows if x["state"]=="done"}
    for x in rows:
        x["needs"] = links[x["id"]]
        x["pending"] = sorted(set(x["needs"])-done)
        x["status"] = {"done":"Done","review":"Review","blocked":"Blocked",
                       "open":"Waiting" if x["pending"] else "Ready"}[x["state"]]
    return {"schema":1,"project":title,"markers":json.loads(markers),"tasks":rows,
            "events":[dict(x) for x in db.execute("SELECT * FROM events ORDER BY seq")]}


def show(data,a):
    if a.command=="csv":
        def cell(text):
            text = str(text)
            return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text
        writer = csv.writer(sys.stdout,lineterminator="\n")
        writer.writerow(("External ID","Summary","Owner role","Acceptance","Status","Depends on","Note"))
        for x in data["tasks"]:
            writer.writerow([cell(v) for v in (x["id"],x["title"],x["owner"],x["acceptance"],
                                             x["status"],",".join(x["needs"]),x["note"])])
        return
    if a.command=="export":
        print(json.dumps(data,ensure_ascii=False,indent=2))
        return
    def tr(key):
        return FA.get(key,key) if a.lang=="fa" else key
    rows = data["tasks"]
    print(tr("Project"),data["project"])
    print(tr("Progress"),str(sum(x["state"]=="done" for x in rows))+"/"+str(len(rows)) if rows else tr("No tasks"))
    if a.command=="next":
        rows = [x for x in rows if x["status"]=="Ready"][:1]
        if not rows:
            print(tr("Next"),"\u2014")
    for x in rows:
        print(x["id"],tr(x["status"]),x["title"],", ".join(x["pending"]))
        if a.command in ("report","next","resume"):
            print(" ",tr("Owner"),x["owner"],tr("Acceptance"),x["acceptance"])
            if x["note"]:
                print(" ",tr("Evidence" if x["state"]=="done" else "Reason"),x["note"])
    if a.command in ("report","resume"):
        for event in data["events"]:
            if event["action"]=="decision":
                print(tr("Decisions"),event["at"],event["note"])


def main():
    a = parse()
    root = a.root.resolve(strict=True)
    require(root.is_dir(),"Choose an existing project directory")
    folder = root/".genesis"
    target = folder/"state.db"
    require(not folder.is_symlink() and not target.is_symlink(),"Refusing redirected project state")
    markers = [m for m in MARKERS if (root/m).is_file() or (root/m).is_dir()]
    if a.command=="doctor":
        print(json.dumps({"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,
                          "initialized":target.is_file(),"root_markers":markers}))
        return 0
    if a.command in ("new","adopt"):
        folder.mkdir(mode=0o700,exist_ok=True)
        require(not target.exists(),"Project already initialized")
        require(not (folder/".gitignore").is_symlink(),"Refusing redirected ignore file")
        with (folder/".gitignore").open("a+",encoding="utf-8") as f:
            f.seek(0)
            if "*" not in f.read().splitlines():
                f.write("\n*\n")
        os.close(os.open(target,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600))
        with closing(sqlite3.connect(target)) as db, db:
            db.executescript(SCHEMA)
            db.execute("INSERT INTO project VALUES (?,?)",(a.text,json.dumps(markers if a.command=="adopt" else [])))
            log(db,a.command,None,a.text)
    require(target.is_file(),"Run new or adopt first")
    write = a.command in ("add","done","decision","block","reopen")
    with closing(sqlite3.connect(target.as_uri()+("?mode=rw" if write else "?mode=ro"),uri=True)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        require(db.execute("PRAGMA user_version").fetchone()[0]==1,"Unsupported project state")
        if write:
            change(db,a)
        data = snapshot(db)
    show(data,a)
    return 0


def cli():
    try:
        return main()
    except (OSError,sqlite3.Error,ValueError,TypeError,KeyError) as exc:
        print("Genesis:",exc,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(cli())
