"""키워드와 작성자 역색인 단위 시험."""

import unittest

from minigit.index import InvertedIndex, normalize_author, search_keywords, tokenize


class TestInvertedIndex(unittest.TestCase):
    def test_tokenize(self):
        """T-IDX-01: 공백 분리, lower, 중복 제거 및 구두점 유지를 확인한다."""
        cases = [
            ("Add Login  feature", ["add", "login", "feature"]),
            ("Login\tADD login\nadd feature", ["login", "add", "feature"]),
            ("Login, login! LOGIN", ["login,", "login!", "login"]),
            ("Straße STRASSE", ["straße", "strasse"]),
            (" \t\n", []),
            ("", []),
        ]
        for message, expected in cases:
            with self.subTest(message=message):
                self.assertEqual(tokenize(message), expected)

    def test_keyword_posting_order_and_case(self):
        """T-IDX-02: 키워드 posting과 대소문자 무관 검색 결과는 생성 순서를 따른다."""
        index = InvertedIndex()
        for commit_hash, message in (
            ("000000c", "Add LOGIN login"),
            ("0000001", "Update feature"),
            ("000000a", "Login fix"),
        ):
            for token in tokenize(message):
                index.add(token, commit_hash)
        self.assertEqual(index.get("login"), ["000000c", "000000a"])
        self.assertEqual(search_keywords(index, "LOGIN"), ["000000c", "000000a"])

    def test_get_returns_copy_and_missing_key_creates_no_posting(self):
        """T-IDX-02: 조회 복사본을 수정하거나 없는 키를 조회해도 색인은 변하지 않는다."""
        index = InvertedIndex()
        index.add("login", "000000c")
        index.add("login", "000000a")
        result = index.get("login")
        result.clear()
        result.append("0000001")
        self.assertEqual(index.get("login"), ["000000c", "000000a"])

        missing = index.get("missing")
        self.assertEqual(missing, [])
        missing.append("0000002")
        self.assertEqual(index.get("missing"), [])
        self.assertNotIn("missing", index._postings)

    def test_d13_author_exact_match(self):
        """T-IDX-03: 작성자 앞뒤 공백과 casefold를 적용해 전체 이름을 비교한다."""
        index = InvertedIndex()
        for commit_hash, author in (
            ("000000c", "Alice"),
            ("0000001", "Bob"),
            ("000000a", "alice"),
            ("0000002", "  Alice\t"),
            ("0000003", "Straße"),
        ):
            index.add(normalize_author(author), commit_hash)

        for query in ("alice", "ALICE", "  Alice\t"):
            with self.subTest(query=query):
                self.assertEqual(index.get(normalize_author(query)), ["000000c", "000000a", "0000002"])
        self.assertEqual(index.get(normalize_author(" Bob ")), ["0000001"])
        self.assertEqual(index.get(normalize_author("STRASSE")), ["0000003"])
        self.assertEqual(index.get(normalize_author("Ali")), [])
        self.assertEqual(index.get(normalize_author("bo")), [])

    def test_d12_keyword_and_search(self):
        """T-IDX-04: 최단 posting이 첫 토큰이 아닐 때도 교집합의 생성 순서를 유지한다."""
        index = InvertedIndex()
        for commit_hash, message in (
            ("000000c", "Add login docs"),
            ("0000001", "Add docs"),
            ("000000a", "Add login"),
            ("0000002", "Add feature"),
            ("0000003", "Update login"),
        ):
            for token in tokenize(message):
                index.add(token, commit_hash)

        self.assertGreater(len(index.get("add")), len(index.get("login")))
        for query in ("add login", "login ADD", "ADD add LOGIN"):
            with self.subTest(query=query):
                self.assertEqual(search_keywords(index, query), ["000000c", "000000a"])
        self.assertEqual(search_keywords(index, "add login docs"), ["000000c"])
        self.assertEqual(search_keywords(index, "log"), [])
        self.assertEqual(search_keywords(index, "add missing"), [])
        self.assertEqual(search_keywords(index, "missing add"), [])
        self.assertEqual(search_keywords(index, "docs feature"), [])
        self.assertEqual(search_keywords(index, " \t\n"), [])
        self.assertEqual(search_keywords(index, ""), [])

        result = search_keywords(index, "add login")
        result.clear()
        self.assertEqual(search_keywords(index, "add login"), ["000000c", "000000a"])
