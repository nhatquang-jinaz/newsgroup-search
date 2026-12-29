import pytest

from app.app import create_app


def test_search_returns_ranked_json(client):
    response = client.get("/api/search?q=space shuttle orbit&k=3")
    data = response.get_json()
    assert response.status_code == 200
    assert data["count"] == 2 and data["took_ms"] >= 0
    scores = [r["score"] for r in data["results"]]
    assert scores == sorted(scores, reverse=True)
    assert all(0 < s <= 1 for s in scores)
    assert data["results"][0]["keywords"]


@pytest.mark.parametrize("url", [
    "/api/search", "/api/search?q=%20%20", "/api/search?q=car&k=0", "/api/search?q=car&k=51",
    "/api/search?q=car&k=abc", "/api/search?q=car&k=-1", "/api/search?q=car&k=2.5",
    "/api/search?q=car&k=%C2%B2", "/api/search?q=car&k=" + "9" * 5000,
    "/api/search?q=car&category=nope", "/api/search?q=" + "a" * 2001,
])
def test_invalid_input_returns_400(client, url):
    response = client.get(url)
    assert response.status_code == 400
    assert response.get_json()["error"]


def test_category_filter(client):
    data = client.get("/api/search?q=car space&category=rec.autos").get_json()
    assert data["count"] > 0
    assert {r["category"] for r in data["results"]} == {"rec.autos"}


def test_out_of_vocabulary_query(client):
    data = client.get("/api/search?q=xin chào").get_json()
    assert data["results"] == [] and "ngoài miền" in data["message"]


def test_email_is_masked(client):
    data = client.get("/api/search?q=nasa").get_json()
    assert "john@example.com" not in data["results"][0]["snippet"]


def test_wrong_method_and_unknown_path_are_json(client):
    assert client.post("/api/search").status_code == 405
    assert client.get("/api/unknown").get_json()["error"]


@pytest.mark.parametrize("url", ["/", "/search", "/dashboard"])
def test_pages_render(client, url):
    assert client.get(url).status_code == 200


def test_missing_model_returns_503(tmp_path):
    client = create_app(tmp_path / "none.joblib").test_client()
    assert client.get("/api/search?q=car").status_code == 503


@pytest.mark.parametrize("query", ["nasa chào", "nasa cha\u0300o"])  # dấu dựng sẵn và dấu rời
def test_non_english_words_are_ignored_and_reported(client, query):
    data = client.get("/api/search", query_string={"q": query}).get_json()
    assert data["ignored_words"] == ["chào"]
    assert "bỏ qua" in data["message"] and data["count"] == 1


def test_full_document(client):
    first = client.get("/api/search?q=nasa").get_json()["results"][0]
    doc = client.get(f"/api/doc/{first['doc_id']}").get_json()
    assert doc["category"] == first["category"] and doc["text"]
    assert "john@example.com" not in doc["text"]
    assert client.get("/api/doc/999999").status_code == 404
