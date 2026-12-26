import unittest
from timeline import validate


class TimelineTests(unittest.TestCase):
    def setUp(self):
        self.shots = [{"camera": "01_Hero", "start": 1, "end": 360},
                      {"kind": "insert", "start": 361, "end": 500},
                      {"camera": "09_Mia", "start": 501, "end": 740}]
        self.cues = [{"start_frame": 352, "end_frame": 360},
                     {"start": 501, "end": 501}, {"start": 361, "end": 500, "kind": "sfx"}]

    def test_boundaries(self):
        result = validate({"fps":20,"frame_end":740,"shots":self.shots}, {"cues":self.cues})
        self.assertEqual(result, dict(fps=20, frames=740, insert_frames=140,
                                     shots_including_insert=3, dialogue_cues=2))

    def test_speech_intersections(self):
        for a,b in [(361,361),(500,500),(359,362),(499,502),(1,740)]:
            with self.subTest(a=a,b=b), self.assertRaisesRegex(ValueError,"speech"):
                validate(self.shots,[dict(start=a,end=b)])

    def test_gaps(self):
        for i, field, n in [(0,'start',2),(2,'end',739),(0,'end',359),(2,'start',502)]:
            shots = list(self.shots)
            shots[i] = {**shots[i],field:n}
            with self.subTest(i=i,field=field), self.assertRaisesRegex(ValueError,"missing coverage"):
                validate(shots,[])

    def test_invalid_frames(self):
        for a,b in [(0,3),(2,1),(740,741),(True,4),(1.0,1),('1',4),(None,3)]:
            with self.subTest(a=a,b=b), self.assertRaises(ValueError):
                validate(self.shots,[dict(start=a,end=b)])

    def test_overlap(self):
        with self.assertRaisesRegex(ValueError,"overlap"):
            validate(self.shots+[self.shots[0]],[])

    def test_insert(self):
        for row in [dict(start=361,end=500,camera="01_Hero"),
                    dict(start=361,end=499,kind="insert"),dict(**self.shots[1],camera="09_Mia")]:
            with self.subTest(row=row),self.assertRaises(ValueError):
                validate([self.shots[0],row,self.shots[2]],[])

    def test_wrong_metadata(self):
        for meta in [dict(fps=24),dict(frame_end=741)]:
            with self.subTest(meta=meta), self.assertRaises(ValueError):
                validate(dict(shots=self.shots,**meta),[])

    def test_unknown_camera(self):
        with self.assertRaisesRegex(ValueError,"09_Mia"):
            validate(self.shots,[],cameras={"01_Hero"})

    def test_bad_schema(self):
        for bad in [None,{},[[]],[dict(start=1,end=2,kind='unknown')],
                    [dict(start=1,end=2,kind='sfx',text='Hello')],
                    [dict(start=1,end=2,start_frame=1,end_frame=2)]]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                validate(self.shots,bad)
