"""python -m unittest discover -s tests"""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "humanizer-bn", "scripts"))
import check_bn as c


class CheckBn(unittest.TestCase):
    def names(self, text, legal=False):
        return [h[0] for h in c.scan(c.nfc(text), legal)[0]]

    def test_sadhu_flagged_in_ordinary_text(self):
        self.assertIn("সাধু form", self.names("আমরা টাকা ফেরত দিব, তাহার পর জানাইব। ইহা ঠিক।"))

    def test_cholito_flagged_in_legal_text(self):
        self.assertIn("চলিত form in legal text", self.names("আমরা টাকা ফেরত দেব।", legal=True))
        self.assertEqual([], self.names("আমরা টাকা ফেরত দিব।", legal=True))

    def test_changed_number_is_reported(self):
        bad, _ = c.compare("৭ দিনের মধ্যে", "১৪ দিনের মধ্যে")
        self.assertTrue(bad)

    def test_same_number_in_other_digits_is_fine(self):
        bad, _ = c.compare("৭ দিনের মধ্যে", "7 দিনের মধ্যে")
        self.assertEqual([], bad)

    def test_dropped_hedge_is_warned(self):
        _, warn = c.compare("দেরি হতে পারে", "দেরি হবে")
        self.assertTrue(warn)


if __name__ == "__main__":
    unittest.main()
