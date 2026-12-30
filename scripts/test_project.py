"""Isolated CLI integration tests using disposable directories."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).with_name("project.py")
FA = "\u067e\u0631\u0648\u0698\u0647"


class ProjectTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def invoke(self, *args, ok=True):
        p = subprocess.run([sys.executable,"-I",str(CLI),"--root",str(self.root),*args],
                           capture_output=True,encoding="utf-8",timeout=8)
        self.assertEqual(p.returncode, 0 if ok else 2, p.stderr)
        return p.stdout

    def add(self, key, *args, ok=True):
        return self.invoke("add",key,"Story "+key,"--accept","Test "+key,*args,ok=ok)

    def test_read_only(self):
        self.assertFalse(json.loads(self.invoke("doctor"))["initialized"])
        self.invoke("status",ok=False)
        self.assertFalse((self.root/".genesis").exists())

    def test_adopt(self):
        (self.root/"package.json").write_text("PRIVATE")
        self.invoke("adopt","Demo")
        self.invoke("new","Other",ok=False)
        data = self.invoke("export")
        self.assertNotIn("PRIVATE",data)
        self.assertEqual(json.loads(data)["markers"],["package.json"])
        self.assertEqual(json.loads(data)["project"],"Demo")

    def test_dag(self):
        self.invoke("new","Demo")
        self.add("A","--after","A",ok=False)
        self.add("A")
        self.add("A",ok=False)
        self.add("B","--after","A")
        self.add("C","--after","B")
        self.invoke("done","B","--evidence","premature",ok=False)
        for key in "ABC":
            self.invoke("done",key,"--evidence","test fixture")
        self.invoke("reopen","A","--reason","new constraint")
        data = json.loads(self.invoke("export"))
        self.assertEqual([x["state"] for x in data["tasks"]],["open","review","review"])
        self.assertEqual(sum(e["action"]=="done" for e in data["events"]),3)

    def test_resume(self):
        self.invoke("new","Demo")
        self.add("A")
        self.add("B")
        self.invoke("block","A","--reason","unavailable")
        self.assertIn("B Ready",self.invoke("next"))
        self.invoke("done","A","--evidence","test",ok=False)
        self.invoke("reopen","A","--reason","available")
        self.invoke("decision",FA)
        self.assertIn(FA,self.invoke("resume"))
        self.assertIn(FA,self.invoke("--lang","fa","report"))
        self.assertIn("Project Demo",self.invoke("status"))
        self.assertIn(FA+" Demo",self.invoke("--lang","fa","status"))

    def test_csv(self):
        import csv
        self.invoke("new","Demo")
        self.invoke("add","A","=2+2","--accept","user, case")
        self.add("B","--after","A")
        rows = list(csv.reader(self.invoke("csv").splitlines()))
        self.assertEqual(rows[1][1],"'=2+2")
        self.assertEqual(rows[1][3],"user, case")
        self.assertEqual(rows[2][5],"A")

    def test_redirect(self):
        folder = self.root/".genesis"
        folder.mkdir()
        target = self.root/"existing"
        target.write_text("unchanged")
        try:
            (folder/".gitignore").symlink_to(target)
        except OSError:
            self.skipTest("No symlink support")
        self.invoke("new","Demo",ok=False)
        self.assertEqual(target.read_text(),"unchanged")


if __name__=="__main__":
    unittest.main()
