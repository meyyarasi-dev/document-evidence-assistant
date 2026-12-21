import tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app import create_app
class CatalogTests(unittest.TestCase):
 def test_persistence_labels_export(self):
  with tempfile.TemporaryDirectory() as d:
   db=str(Path(d)/"docs.db")
   c=TestClient(create_app(db));i=c.post("/documents",json={"title":"SQLite","text":"SQLite transactions provide atomic commits and rollbacks."}).json()["id"]
   c.put(f"/documents/{i}/labels",json={"labels":["DB","db"]})
   c=TestClient(create_app(db));self.assertEqual(c.get("/catalog?label=db").json()["total"],1)
   self.assertEqual(len(c.get(f"/documents/{i}/export").json()["chunks"][0]["sha256"]),64)
   self.assertEqual(c.get("/index/stats").json()["documents"],1)
   c.delete(f"/documents/{i}");self.assertEqual(TestClient(create_app(db)).get("/catalog").json()["total"],0)
 def test_document_filter(self):
  c=TestClient(create_app());i=c.post("/documents",json={"title":"One","text":"Python raises exceptions for invalid operations."}).json()["id"]
  self.assertEqual(c.post("/ask",json={"question":"Python","document_ids":[]}).json()["sources"],[])
  self.assertEqual(c.post("/ask",json={"question":"Python","document_ids":[i]}).json()["sources"][0]["document_id"],i)
