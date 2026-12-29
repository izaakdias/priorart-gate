import pytest

from gate import Document, Office, Target, classify, is_hidden_by_date_filter

TARGET = Target("US1B2", "Target", "2020-01-01", frozenset({"EP1A1"}), ())


@pytest.mark.parametrize(
    ("document_id", "published", "priority", "ep", "us"),
    [
        pytest.param("CN9A", "2019-12-31", None, "full", "full", id="published before"),
        pytest.param(
            "US9A1", "2020-01-01", "2019-06-01", "not_prior_art", "full", id="earlier US filing"
        ),
        pytest.param(
            "EP9A1",
            "2020-06-01",
            "2019-06-01",
            "novelty_only",
            "not_prior_art",
            id="earlier EP filing",
        ),
        pytest.param(
            "WO9A1", "2020-06-01", "2019-06-01", "novelty_only", "full", id="earlier WO filing"
        ),
        pytest.param(
            "CN9A",
            "2020-06-01",
            "2019-06-01",
            "not_prior_art",
            "not_prior_art",
            id="earlier CN filing",
        ),
        pytest.param(
            "US9A1", "2021-01-01", "2020-02-01", "not_prior_art", "not_prior_art", id="filed later"
        ),
        pytest.param(
            "US9A1", "2021-01-01", "2020-01-01", "family", "family", id="same priority date"
        ),
        pytest.param("US9A1", "2021-01-01", None, "check", "check", id="missing priority date"),
        pytest.param("US9A1", None, "2019-01-01", "check", "check", id="missing publication date"),
        pytest.param("EP1A1", "2019-01-01", "2018-01-01", "family", "family", id="same family"),
    ],
)
def test_classify(document_id, published, priority, ep, us):
    document = Document(document_id, "", published, priority)
    assert classify(TARGET, document, Office.EP) == ep
    assert classify(TARGET, document, Office.US) == us


@pytest.mark.parametrize(
    ("document_id", "published", "hidden"),
    [("CN9A", "2019-12-31", False), ("US9A1", "2020-06-01", True), ("CN9A", "2020-06-01", False)],
)
def test_hidden_by_date_filter(document_id, published, hidden):
    document = Document(document_id, "", published, "2019-06-01")
    assert is_hidden_by_date_filter(TARGET, document) is hidden
