import tempfile
import unittest
from pathlib import Path
import native_tools as n

class Tests(unittest.TestCase):
    def test_math(self):
        self.assertEqual(n.calculate("divide","1/3","7/8")["value"],"8/21")
        with self.assertRaises(ValueError): n.calculate("add","__import__('os')","1")
    def test_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); vault=root/"recover"
            item=n.record(vault,root,"original.txt",b"original")
            self.assertEqual(n.records(vault)[0]["sha256"],n.digest(b"original"))
            dest=root/"restored"
            n.restore(vault,item["id"],dest)
            self.assertEqual(dest.read_bytes(),b"original")
            with self.assertRaises(FileExistsError): n.restore(vault,item["id"],dest)
            (vault/item["id"]/"payload").write_bytes(b"altered!")
            with self.assertRaises(ValueError): n.restore(vault,item["id"],root/"other")
            self.assertEqual(n.records(vault)[0]["status"],"unresolved")
if __name__=="__main__": unittest.main()
