"""Revision-bounded practice evidence and privacy. Disposable synthetic journals only."""
from hashlib import sha256
from pathlib import Path
import json
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest


from behavior_layer.choice_origin import Choice, OPEN
# Synthetic choices in these fixtures have no user direction.
INVITATION = Choice("invitation", OPEN)
from behavior_layer import experience as e, personal_history as h, introspection, practice
from behavior_layer.evidence import _key

NOW=1800000000
REPORT={}
MATERIAL=("material.read",)


class MethodTrace(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)/"owner"
        self.topic=None
        self.rev=0

    def save(self,sid,op="revisit",facts=(),stamp=None,offer=None,**fields):
        if op=="start":
            self.rev=0
            fields.setdefault("category","method")
            fields.setdefault("title","合成观察")
        else:
            fields.update(id=self.topic,base_revision=self.rev)
        self.rev+=1
        ep=_key("case",sid,str(self.rev))
        pending=h.prepare(self.root,dict(op=op,**fields),ep,session=sid)
        self.topic=pending["id"]
        self.assertEqual(h.commit(self.root,sid,ep,NOW+self.rev if stamp is None else stamp,
                                  pending,facts,None,offer=offer,origin=INVITATION),"saved")

    def trace(self,n=None):
        args=dict(op="trace",id=self.topic)
        if n is not None:args["entry_revision"]=n
        return h.inspect(self.root,args,"reader",NOW+500)

    def test_replay_matches_recorded_totals(self):
        frozen=[]
        def step(*args,**kwargs):
            self.save(*args,**kwargs)
            view=self.trace()
            frozen.append(view)
            current=h.inspect(self.root,dict(op="read",id=self.topic),"reader",NOW+500)
            summary=view["practice"]
            for field in ("independent_sessions","method","supported"):
                self.assertEqual(summary[field],current["practice"][field])
            self.assertEqual(view["milestones"][-1].get("practice_evidence"),
                             current["history"][0].get("practice_evidence"))
            self.assertEqual(summary["through_revision"],self.rev)
            self.assertFalse({"offers","phase","kept","started","acted_after_offer"}&summary.keys())
        step("origin","start",MATERIAL,practice="read_material")
        step("origin",facts=MATERIAL,effect="supports",thought="同一会话")
        step("second",facts=MATERIAL,effect="supports",thought="另一会话")
        with h.database(self.root) as db:
            cue=practice.offer(db,_key("prompt"),"exploration",NOW+4,lambda _:True)
        self.assertIsNotNone(cue)
        step("prompt",facts=MATERIAL,effect="supports",thought="跟随提示",offer=cue)
        step("opposed",effect="mixed",thought="不一定适用")
        step("change","revise",("check.passed",),title="后来的办法",thought="换个方式",practice="check_work")
        step("mixed",facts=("check.passed","check.failed"),effect="supports",thought="合成测试")
        step("work",facts=("check.passed",),effect="supports",thought="检查结果")
        step("pause","pause",days=2)
        step("resume","resume")
        step("withdraw","withdraw")
        self.assertEqual([v["practice"]["independent_sessions"] for v in frozen],[1,1,2,2,2,1,1,2,2,2,2])
        self.assertEqual([v["practice"]["counterexamples"] for v in frozen],[0]*4+[1]+[0]*6)
        self.assertEqual([v["practice"]["observations"] for v in frozen],[1,2,3,4,5,1,2,3,3,3,3])
        self.assertEqual([self.trace(i+1) for i in range(len(frozen))],frozen)
        self.assertNotIn("后来的办法",str(frozen[:5]))
        self.assertNotIn("check_work",str(frozen[:5]))
        self.assertNotIn("不一定适用",str(frozen[:4]))
        REPORT["cutoffs"]=len(frozen)

    def test_older_than_display_window(self):
        self.save("one","start",MATERIAL,practice="read_material")
        with h.database(self.root,True) as db:
            for rev in range(2,202):
                session="two" if rev==2 else "one"
                db.execute("INSERT INTO choice_origins_v1 VALUES(?,?,?,?)",
                   (_key("event",str(rev)), "invitation", "open_invitation", "open_invitation"))
                db.execute("INSERT INTO entries VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                    (self.topic,rev,1,_key("event",str(rev)),NOW-rev,_key(session),"revisit",
                     "challenges" if rev==3 else "supports","{}",json.dumps(MATERIAL),"null"))
            db.execute("UPDATE topics SET revision=201")
        end=self.trace(200)
        self.assertGreater(end["window_start"],3)
        self.assertEqual(end["practice"]["from_revision"],1)
        self.assertEqual(end["practice"]["observations"],200)
        self.assertEqual(end["practice"]["independent_sessions"],2)
        self.assertEqual(end["practice"]["counterexamples"],1)
        self.assertEqual(end["counterexamples_in_window"],0)
        for point in end["milestones"]:
            self.assertEqual(point["practice_evidence"]["reason"],"same_session")
        REPORT["period_records"]=end["practice"]["observations"]

    def test_sparse_nodes_use_requested_period(self):
        self.save("a","start",MATERIAL,practice="read_material")
        self.save("b",facts=MATERIAL,effect="supports",thought="再试")
        self.save("c","revise",("notes.read",),practice="read_notes",thought="改成读手记")
        self.save("d",facts=("notes.read",),effect="supports",thought="再试")
        self.save("e","pause")
        current=self.trace()
        self.assertNotIn("practice_evidence",current["milestones"][-1])
        self.assertEqual(current["practice"]["observations"],2)
        self.assertEqual(current["practice"]["from_revision"],3)
        earlier=self.trace(2)
        self.assertTrue(earlier["milestones"][0]["practice_evidence"]["current_period"])
        self.assertFalse(current["milestones"][0]["practice_evidence"]["current_period"])
        self.assertEqual(current["milestones"][0]["practice_evidence"]["method"],"read_material")

    def test_future_rows_and_current_state_are_unnecessary(self):
        self.save("a","start",MATERIAL,practice="read_material")
        saved=self.trace(1)
        self.save("b",effect="mixed",thought="晚到的反例")
        with h.database(self.root,True) as db:
            db.execute("UPDATE entries SET facts='bad-json',words='bad-json',stamp=0 WHERE revision=2")
        path=self.root/"personal-history-v1.sqlite"
        digest=sha256(path.read_bytes()).digest()
        def guard(op,table,column,*_):
            if op==sqlite3.SQLITE_READ and (table=="topics" or
                    table=="practice_v1" and column in ("started","kept")):
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK
        with h.database(self.root) as db:
            db.set_authorizer(guard)
            self.assertEqual(introspection.trace(db,self.topic,1),saved)
        self.assertEqual(digest,sha256(path.read_bytes()).digest())

    def test_clock_ambiguity_and_other_topic_privacy(self):
        for shift in (1,0,-1):
            self.root=self.root.parent/("owner"+str(shift))
            self.save("old-a","start",MATERIAL,practice="read_material",title="私有来源")
            self.save("old-b",facts=MATERIAL,effect="supports",thought="隐去细节")
            hidden=self.topic
            self.save("shared-session","start",MATERIAL,practice="read_material",stamp=NOW+50)
            initial=self.trace(1)
            with h.database(self.root) as db:
                cue=practice.offer(db,_key("shared-session"),"exploration",NOW+51,lambda _:True)
            self.assertEqual(cue.topic,hidden)
            h.commit(self.root,"shared-session",_key("later"),NOW+50+shift,None,[],None,offer=cue)
            view=self.trace(1)
            for secret in ("私有来源","隐去细节","shared-session",hidden,_key("shared-session").hex()):
                self.assertNotIn(secret,str(view))
            if shift==1:
                self.assertEqual(view,initial)
            else:
                decision=view["milestones"][0]["practice_evidence"]
                self.assertIn("无法确认",decision["why"])
                self.assertIn("回执",view["practice"]["basis"])
                self.assertEqual(decision["reason"],"prompted")
                self.assertEqual(view["practice"]["independent_sessions"],0)
        REPORT["clock_cases"]=3

    def test_no_practice_context_when_unrelated(self):
        for i,category in enumerate(("interest","method","self_view")):
            self.save("plain"+str(i),"start",category=category)
            self.assertNotIn("practice",self.trace())
            self.assertNotIn("practice_evidence",str(self.trace()))
        with self.assertRaisesRegex(h.Invalid,"revision_unavailable"):
            self.trace(2)

    def test_change_to_untracked_period(self):
        self.save("a","start",MATERIAL,practice="read_material")
        self.save("b","revise",thought="不再用固定办法")
        self.assertNotIn("practice",self.trace(2))
        self.assertNotIn("practice_evidence",self.trace(2)["milestones"][-1])
        self.assertIn("practice",self.trace(1))

    def test_help_and_scope(self):
        doc=h.inspect(None,dict(op="help",about="trace"),"none")
        self.assertIn("现存提示回执",doc["rules"])
        for phrase in ("这条做法当时有哪些独立依据？","回到第六笔，算几次独立尝试？","改口前这条做法有反例吗？"):
            self.assertIn("entry_revision",e.invitation(phrase,"conversation"))
        self.assertIn("persona_journal read",e.invitation("这条做法为什么只算一次独立尝试？","conversation"))
        for phrase in ("只给这串追问的统计。当时有几次独立尝试？","别翻旧记录，当时有几次独立尝试？"):
            self.assertNotIn("persona_journal trace",e.invitation(phrase,"conversation"))


if __name__=="__main__":
    result=unittest.main(verbosity=2,exit=False).result
    if not result.wasSuccessful():raise SystemExit(1)
    print("METHOD_TRACE_RESULT "+json.dumps(REPORT))
