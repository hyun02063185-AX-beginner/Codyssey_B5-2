"""세션 해시 생성기의 유일성, 충돌 탐사 및 입력 경계 단위 시험."""

from datetime import datetime
import hashlib
import unittest

from minigit.hashing import HashGenerator, HashSpaceExhausted


TIMESTAMP = datetime(2026, 12, 22, 10, 0, 0, 123456)


class TestHashGenerator(unittest.TestCase):
    def test_unique_fixed_width_hashes(self):
        """T-HASH-01: 1,000개 해시가 유일하고 7자리 소문자 16진수이다."""
        generator = HashGenerator()
        hashes = [generator.issue(f"Commit {i}", "Alice", TIMESTAMP) for i in range(1000)]
        self.assertEqual(len(set(hashes)), 1000)
        for commit_hash in hashes:
            self.assertEqual(len(commit_hash), 7)
            self.assertTrue(all(char in "0123456789abcdef" for char in commit_hash))

    def test_d01_identical_inputs(self):
        """T-HASH-02: 같은 메시지, 작성자, 시각에서도 해시를 중복 발급하지 않는다."""
        generator = HashGenerator()
        hashes = [generator.issue("Add login", "Alice", TIMESTAMP) for _ in range(100)]
        self.assertEqual(len(set(hashes)), 100)

    def test_d01_default_candidate(self):
        """T-HASH-02: 기본 후보와 카운터를 독립 계산한 SHA-1 값과 대조한다."""
        generator = HashGenerator()
        message = "로그인 추가\ud800"
        author = "Alice"
        for counter in (1, 2):
            data = f"{counter}:Alice:{message}:2026-12-22T10:00:00.123456"
            expected = hashlib.sha1(data.encode("utf-8", errors="surrogatepass")).hexdigest()[:7]
            self.assertEqual(generator.issue(message, author, TIMESTAMP), expected)

    def test_d01_collision_probing(self):
        """T-HASH-03: 고정 후보의 연쇄 충돌과 최댓값에서의 순환을 확인한다."""
        calls = []

        def candidate(counter, author, message, timestamp):
            calls.append((counter, author, message, timestamp))
            return "FFFFFFF"

        generator = HashGenerator(candidate=candidate)
        result = [generator.issue("Commit", "Alice", TIMESTAMP) for _ in range(4)]
        self.assertEqual(result, ["fffffff", "0000000", "0000001", "0000002"])
        self.assertEqual(calls, [(i, "Alice", "Commit", TIMESTAMP) for i in range(1, 5)])

    def test_d14_candidate_format(self):
        """T-HASH-01: 후보를 소문자화하고 앞 width자리만 사용한다."""
        for width, expected in (
            (1, "0"), (7, "0abcdef"), (40, "0abcdef" + "a" * 33),
        ):
            with self.subTest(width=width):
                generator = HashGenerator(width=width, candidate=lambda *args: "0ABCDEF" + "A" * 33)
                self.assertEqual(generator.issue("Commit", "Alice", TIMESTAMP), expected)

    def test_d14_invalid_width(self):
        """T-HASH-05: 폭은 1부터 40까지의 정수만 허용한다."""
        for width in (0, -1, 41, 1.0, "7", True, False, None):
            with self.subTest(width=width), self.assertRaises(ValueError):
                HashGenerator(width=width)

    def test_d14_invalid_candidate(self):
        """T-HASH-03: 짧거나 ASCII 16진수가 아닌 후보는 ValueError이다."""
        for value in (
            "", "abcdef", "+123456", "-123456", "1_23456", " 123456",
            "123456 ", "0x12345", "abcdefg", "1234567g", "１２３４５６７", 1234567, None,
        ):
            with self.subTest(value=value):
                generator = HashGenerator(candidate=lambda *args: value)
                with self.assertRaises(ValueError):
                    generator.issue("Commit", "Alice", TIMESTAMP)

    def test_d01_counter_after_invalid_candidate(self):
        """T-HASH-03: 실패한 발급 요청도 카운터를 증가시키고 해시는 소비하지 않는다."""
        candidates = ["invalid", "0000000", "0000000"]
        generator = HashGenerator(candidate=lambda counter, *args: candidates[counter - 1])
        with self.assertRaises(ValueError):
            generator.issue("Commit", "Alice", TIMESTAMP)
        self.assertEqual(generator.issue("Commit", "Alice", TIMESTAMP), "0000000")
        self.assertEqual(generator.issue("Commit", "Alice", TIMESTAMP), "0000001")

    def test_d14_exhaustion(self):
        """T-HASH-05: 폭 1의 모든 값 발급 후 후보 계산 전에 고갈 예외가 계속 발생한다."""
        calls = []

        def candidate(counter, author, message, timestamp):
            calls.append(counter)
            return "f"

        generator = HashGenerator(width=1, candidate=candidate)
        hashes = [generator.issue("Commit", "Alice", TIMESTAMP) for _ in range(16)]
        self.assertEqual(hashes, list("f0123456789abcde"))
        self.assertEqual(len(set(hashes)), 16)
        for _ in range(2):
            with self.assertRaises(HashSpaceExhausted):
                generator.issue("Commit", "Alice", TIMESTAMP)
        self.assertEqual(calls, list(range(1, 17)))
