import unittest
from dataclasses import replace
from verification.transactions.flit_item import FlitItem


class TestFlitItem(unittest.TestCase):
    def setUp(self):
        self.h = FlitItem(10, 1, 1, 0, 0xFFFF, (10 << 40) | 0x0401)

    def test_layout(self):
        self.h.validate()
        fields = "00001010" "001" "1" "0" + "1"*16 + f"{self.h.data:0128b}"
        self.assertEqual(self.h.pack(), int(fields, 2))
        self.assertEqual(FlitItem.unpack(int(fields, 2)), self.h)
        self.assertEqual(FlitItem(0, 0, 0, 1, 1, 0).pack(), (1<<144)|(1<<128))

    def test_raw_limits(self):
        for word in (0, (1<<157)-1):
            self.assertEqual(FlitItem.unpack(word).pack(), word)
        for word in (-1, 1<<157):
            self.assertRaises(ValueError, FlitItem.unpack, word)
        for key, _, width in FlitItem._LAYOUT:
            for value in (-1, 1<<width):
                self.assertRaises(ValueError, replace, self.h, **{key: value})

    def test_vcs(self):
        for vc in range(5):
            replace(self.h, vc_id=vc).validate()
        for vc in range(5, 8):
            bad = replace(self.h, vc_id=vc)
            self.assertEqual(FlitItem.unpack(bad.pack()), bad)
            self.assertRaises(ValueError, bad.validate)

    def test_keep(self):
        tail = FlitItem(0, 2, 0, 1, 1, 0xAB)
        for n in range(1, 17):
            replace(tail, keep=(1<<n)-1).validate()
        for mask in (0, 2, 5, 0xFFFE):
            self.assertRaises(ValueError, replace(tail, keep=mask).validate)
        self.assertRaises(ValueError, replace(self.h, keep=1).validate)

    def test_framing(self):
        for bad in (replace(self.h, head=0), replace(self.h, tail=1),
                    replace(self.h, dst_ep=11),
                    replace(self.h, dst_ep=76, data=76<<40)):
            self.assertRaises(ValueError, bad.validate)
