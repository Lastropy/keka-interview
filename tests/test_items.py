import unittest

from fastapi.testclient import TestClient

from app.main import app


class ItemApiTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_create_returns_201_and_body(self):
        r = self.client.post("/items", json={"name": "first"})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["name"], "first")
        self.assertEqual(r.json()["status"], "CREATED")

    def test_empty_name_is_422(self):
        r = self.client.post("/items", json={"name": ""})
        self.assertEqual(r.status_code, 422)

    def test_unknown_id_is_404(self):
        r = self.client.get("/items/nope")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json()["error"], "not_found")

    def test_get_after_create(self):
        created = self.client.post("/items", json={"name": "x"}).json()
        r = self.client.get(f"/items/{created['id']}")
        self.assertEqual(r.json()["name"], "x")

    def test_list_filters_by_query_param(self):
        self.client.post("/items", json={"name": "only-me"})
        r = self.client.get("/items", params={"name": "only-me"})
        self.assertEqual([i["name"] for i in r.json()], ["only-me"])


    def _status(self, item_id, status):
        return self.client.patch(f"/items/{item_id}/status", json={"status": status})

    def test_allowed_transitions_then_final_state(self):
        item_id = self.client.post("/items", json={"name": "t"}).json()["id"]
        self.assertEqual(self._status(item_id, "IN_PROGRESS").status_code, 200)
        r = self._status(item_id, "DONE")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "DONE")
        self.assertEqual(self._status(item_id, "IN_PROGRESS").status_code, 409)  # DONE is final

    def test_skipping_a_step_is_409(self):
        item_id = self.client.post("/items", json={"name": "s"}).json()["id"]
        self.assertEqual(self._status(item_id, "DONE").status_code, 409)

    def test_delete_then_get_is_404(self):
        item_id = self.client.post("/items", json={"name": "d"}).json()["id"]
        self.assertEqual(self.client.delete(f"/items/{item_id}").status_code, 204)
        self.assertEqual(self.client.get(f"/items/{item_id}").status_code, 404)
        self.assertEqual(self.client.delete(f"/items/{item_id}").status_code, 404)

    def test_unknown_status_is_422(self):
        item_id = self.client.post("/items", json={"name": "u"}).json()["id"]
        self.assertEqual(self._status(item_id, "NOPE").status_code, 422)


class RepositoryTest(unittest.TestCase):
    def test_only_one_concurrent_status_change_wins(self):
        from concurrent.futures import ThreadPoolExecutor

        from app.errors import Conflict
        from app.models import Item, ItemStatus
        from app.repository import InMemoryRepository

        repo = InMemoryRepository()
        item = Item(name="race")
        repo.add(item)

        def attempt(_):
            try:
                repo.update_status(item.id, ItemStatus.CREATED, ItemStatus.IN_PROGRESS)
                return "won"
            except Conflict:
                return "lost"

        with ThreadPoolExecutor(max_workers=20) as pool:
            results = list(pool.map(attempt, range(20)))
        self.assertEqual(results.count("won"), 1)

    def test_copies_and_update(self):
        from app.models import Item
        from app.repository import InMemoryRepository

        repo = InMemoryRepository()
        item = Item(name="a")
        repo.add(item)
        copy = repo.get(item.id)
        copy.name = "b"
        self.assertEqual(repo.get(item.id).name, "a")  # not saved until update()
        repo.update(copy)
        self.assertEqual(repo.get(item.id).name, "b")


if __name__ == "__main__":
    unittest.main()
