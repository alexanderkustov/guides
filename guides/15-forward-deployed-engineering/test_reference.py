import unittest
from pathlib import Path
from reference import preview, read_csv
ROOT=Path(__file__).resolve().parent
DAY="2027-01-04"
def row(b, unit, revision=1, checkout=DAY, status="confirmed"):
    return {"booking_id":b,"unit":unit,"revision":str(revision),"checkout_date":checkout,"status":status}
class ReferenceTests(unittest.TestCase):
    def test_fixture(self):
        report=preview(read_csv(ROOT/"bookings.csv"),DAY)
        self.assertEqual(report["tasks"],[{"unit":"Studio-A","booking_id":"B001"},{"unit":"Studio-E","booking_id":"B006"}])
        self.assertEqual({x["reason"] for x in report["review"]},{"conflicting_latest_revision","same_unit_collision"})
        self.assertEqual(len(report["review"]),2)
    def test_dedup(self):
        self.assertEqual(len(preview([row("A","X")]*2,DAY)["tasks"]),1)
    def test_cancelled_and_moved(self):
        rows=[row("A","X"),row("A","X",2,status="cancelled"),row("B","Y"),row("B","Y",2,checkout="2027-01-05")]
        self.assertEqual(preview(rows,DAY)["tasks"],[])
    def test_conflicting_latest_withholds_unit(self):
        rows=[row("A","X"),row("A","X",status="cancelled"),row("B","X")]
        report=preview(rows,DAY)
        self.assertEqual(report["tasks"],[])
        self.assertEqual(len(report["review"]),2)
    def test_collisions(self):
        report=preview([row("A","X"),row("B","X")],DAY)
        self.assertEqual(report["tasks"],[])
        self.assertEqual(report["review"][0]["booking_ids"],["A","B"])
    def test_order_invariance(self):
        rows=read_csv(ROOT/"bookings.csv")
        self.assertEqual(preview(rows,DAY),preview(reversed(rows),DAY))
    def test_invalid(self):
        for bad in [row("A","X",0),row("A","X",checkout="wrong"),row("A","X",status="unknown")]:
            with self.assertRaises(ValueError): preview([bad],DAY)
    def test_empty_today(self):
        self.assertEqual(preview([row("A","X",checkout="2027-01-05")],DAY)["tasks"],[])
if __name__=="__main__": unittest.main()
