import unittest
from fastapi.testclient import TestClient
from app import create_app
class RetrievalTests(unittest.TestCase):
 def test_rank_and_cite(self):
  c=TestClient(create_app())
  first=c.post("/documents",json={"title":"Databases","text":"SQLite uses transactions and database locking to protect writes."}).json()["id"]
  c.post("/documents",json={"title":"Weather","text":"Rain and sunshine are common weather conditions."})
  result=c.post("/ask",json={"question":"SQLite database locking"}).json()
  self.assertEqual(result["sources"][0]["document_id"],first)
  self.assertIn("transactions",result["answer"])
 def test_no_match(self):
  c=TestClient(create_app())
  self.assertEqual(c.post("/ask",json={"question":"something"}).json()["sources"],[])
