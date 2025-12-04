import unittest
from antigravity_rag.ingest import chunk_text

class TestIngest(unittest.TestCase):
    def test_chunk_text(self):
        text = "a" * 1000
        chunks = chunk_text(text, chunk_size=100, overlap=10)
        self.assertEqual(len(chunks), 11) # 1000 chars, 100 chunk, 10 overlap -> 0-100, 90-190, ...
        self.assertEqual(len(chunks[0]), 100)
        self.assertEqual(len(chunks[-1]), 10) # Remainder

if __name__ == "__main__":
    unittest.main()
