import unittest
from rag_next import metrics
class TestMetrics(unittest.TestCase):
    def test_rank(self):
        self.assertEqual(metrics([{"source":"a"},{"source":"b"}],"b"),
                         {"hit_at_1":0,"hit_at_3":1,"hit_at_5":1,"rr_at_5":0.5})
    def test_missing(self):
        self.assertEqual(metrics([],"a"),{"hit_at_1":0,"hit_at_3":0,"hit_at_5":0,"rr_at_5":0})
if __name__=="__main__": unittest.main()
