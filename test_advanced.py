import unittest
from fastapi.testclient import TestClient
from app import create_app
from ranking import bm25
class ResearchTests(unittest.TestCase):
    def test_bm25_and_phrase(self):
        c=TestClient(create_app())
        i=c.post("/documents",json={"title":"SQL","text":"Database transactions prevent partial changes. Transactions provide atomic commits."}).json()["id"]
        j=c.post("/documents",json={"title":"SQL 2","text":"Atomic commits are important in database transactions."}).json()["id"]
        c.post("/documents",json={"title":"Other","text":"Gardening and flowers are relaxing hobbies."})
        hits=c.post("/research/search",json={"query":"database transactions","phrase":True}).json()["results"]
        self.assertEqual({r["document_id"] for r in hits},{i,j})
        self.assertEqual(c.get(f"/research/related/{i}").json()["related"][0]["id"],j)
        self.assertIn("transactions",[k["term"] for k in c.get(f"/documents/{i}/keywords").json()["keywords"]])
    def test_unicode(self):
        self.assertEqual(bm25("தமிழ்",["English","தமிழ் மொழி"])[0][0],1)
