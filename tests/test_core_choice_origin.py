"""Synthetic origin tests. Never access the live profile."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import sys


from behavior_layer import choice_origin as co, personal_history as journal, practice
from behavior_layer.evidence import _key


def classify(text, **options):
    return co.from_turn({"text":text},text,**options)


class Origins(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/"demo"

    def test_topic_and_method_differ(self):
        for text in ("去读点东西，文章你挑。","Please read something, you choose."):
            choice=classify(text)
            self.assertEqual(choice.topic, co.OPEN)
            self.assertEqual(choice.method("read_material"),co.USER)
            self.assertNotEqual(choice.method("check_work"),co.USER)
        item=classify("今天请你研究一下天文，怎么做你决定")
        self.assertEqual(item.topic,co.USER)
        self.assertIn(item.method("read_material"),co.FREE)

    def test_unprompted_action_is_not_discarded(self):
        for text in ("早啊", "今天在忙什么呀？", "你出门逛一会儿吧，方向随你", "How was your day?"):
            item=classify(text)
            self.assertIn(item.topic,co.FREE)
            self.assertIn(item.method("read_material"),co.FREE)

    def test_explicit(self):
        for text in ("我指定你先用阅读材料这个方法，读我指定的 camera 这篇，不用选别的。",
                     "读《窗》", "请看看这篇文章", "去读天文学", "Read this article", "请你读 camera"):
            item=classify(text, readings=[dict(id="camera",title="Camera")])
            self.assertEqual((item.topic,item.method("read_material")),(co.USER,co.USER),text)
        for method,text in (("check_work","先运行测试"),("open_draft","打开原稿"),("read_notes","先看手记")):
            self.assertEqual(classify(text).method(method),co.USER)

    def test_inconsistent_and_ambiguous(self):
        for item in (co.from_turn({"text":"请先阅读"},"随你"),classify("继续吧"),
                     co.from_turn({"text":"随意","attachments_v1":[{}]},"随意"),
                     classify("好",readings=[dict(id="camera")],history=[dict(role="user", content="读 camera")])):
            self.assertEqual(item,co.Choice())

    def test_mixed_direction_and_history(self):
        for i,(text,sid,acts) in enumerate([
                ("读这一篇", "a",True),("你自己挑", "b",True),("你自己挑","b",True),
                ("你自己挑","c",False),("你自己挑","d",True)],1):
            ep=_key("event",str(i))
            data=(dict(op="start",category="method",title="test",practice="read_material") if i==1 else
                  dict(op="revisit",id=topic,base_revision=i-1,thought="example",effect="supports"))
            a=journal.prepare(self.root,data,ep,session=sid)
            topic=a["id"]
            journal.commit(self.root,sid,ep,1800000000+i,a,["material.read"] if acts else [],None,
                           origin=classify(text))
            row=journal.inspect(self.root,dict(op="read",id=topic),"viewer",1800000010)
            self.assertEqual(row["practice"]["independent_sessions"],[0,1,1,1,2][i-1])
            self.assertEqual(row["practice"]["phase"],"trial" if i==5 else "waiting")
        for r in range(1,6):
            trace=journal.inspect(self.root,dict(op="trace",id=topic,entry_revision=r),"viewer")
            self.assertEqual(trace["practice"]["independent_sessions"],[0,1,1,1,2][r-1])
        with journal.database(self.root,True) as db:
            db.execute("DROP TABLE choice_origins_v1")
            db.execute("DROP TABLE verified_trials_v1")
        path=self.root/"personal-history-v1.sqlite"
        before=hashlib.sha256(path.read_bytes()).digest()
        old=journal.inspect(self.root,dict(op="read",id=topic),"viewer",1800000010)
        self.assertEqual(old["practice"]["independent_sessions"],0)
        self.assertEqual(old["practice"]["phase"],"waiting")
        self.assertEqual(len(old["history"]),5)
        with journal.database(self.root) as db:
            self.assertIsNone(practice.offer(db,_key("elsewhere"),"exploration",1800000010,lambda _:True))
        self.assertEqual(hashlib.sha256(path.read_bytes()).digest(),before)


if __name__=="__main__":
    unittest.main()
