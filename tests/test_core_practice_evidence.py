"""Private method explanations. Generated facts, session keys and local databases only."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest


from behavior_layer import experience as e, personal_history as h, practice as p
from behavior_layer.evidence import _key

NOW=1800000000
RESULT={}
FIELDS={"method","current_period","reason","why","adds_session","supports"}


class Evidence(unittest.TestCase):
    def setUp(self):
        box=TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.root=Path(box.name)/"owner"
        self.n=0

    def topic(self,db,method="read_material",category="method",length=1):
        self.n+=1
        topic=f"{self.n:024x}"
        db.execute("INSERT INTO topics VALUES(?,?,?,?,?,?,?,?)",
                   (topic,category,"本话题","active",length,1,NOW,b"last"))
        if method is not None:
            db.execute("INSERT INTO practice_v1 VALUES(?,?,?,NULL,NULL)",(topic,1,method))
        return topic

    def entry(self,db,topic,rev,facts=(),effect="open",sid="trial",op="revisit",period=1,when=NOW):
        db.execute("INSERT INTO choice_origins_v1 VALUES(?,?,?,?)",
                   (_key(topic,str(rev)), "invitation", "open_invitation", "open_invitation"))
        db.execute("INSERT INTO entries VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                   (topic,rev,period,_key(topic,str(rev)),when,_key(sid),op,effect,"{}",json.dumps(facts),"null"))

    def visit(self,db,source,sid,stamp):
        db.execute("INSERT INTO practice_visits_v1 VALUES(?,?,?,?,?,?)",
                   (source,1,_key(sid),_key("private",source,sid),stamp,0))

    def read(self,topic,offset=0):
        return h.inspect(self.root,dict(op="read",id=topic,offset=offset),"observer",NOW+20)

    def test_combinations_match_totals(self):
        checked=0
        with h.database(self.root,True) as db:
            for method,effect,delta,present,failed in product(
                    p.METHODS,("supports","open","mixed","challenges"),(-1,0,1,None),(False,True),(False,True)):
                topic=self.topic(db,method)
                source=self.topic(db,method)
                sid="viewer-"+str(checked)
                if delta is not None:self.visit(db,source,sid,NOW+delta)
                facts=[p.METHODS[method][1]] if present else []
                if failed:facts.append("check.failed")
                self.entry(db,topic,1,facts,effect,sid)
                row=db.execute("SELECT * FROM topics WHERE id=?",(topic,)).fetchone()
                data=[dict(revision=1,period=1,op="revisit")]
                p.decorate(db,row,data)
                result=data[0]["practice_evidence"]
                self.assertEqual(set(result),FIELDS)
                self.assertEqual(result["method"],method)
                self.assertTrue(result["why"] and result["current_period"])
                if effect in ("mixed","challenges"):reason="counterexample"
                elif method=="check_work" and failed:reason="mixed_checks" if present else "check_failed"
                elif not present:reason="missing_action"
                elif effect=="open":reason="open"
                elif delta in (-1,0):reason="prompted"
                else:reason="first_in_session"
                self.assertEqual(result["reason"],reason)
                self.assertEqual(result["adds_session"],reason=="first_in_session")
                self.assertIs(result["supports"],result["adds_session"])
                info=p.describe(db,row,NOW)
                self.assertEqual(info["independent_sessions"],int(result["adds_session"]))
                self.assertEqual(info["supported"],result["supports"])
                checked+=1
        self.assertEqual(checked,256)
        RESULT["combinations"]=checked

    def test_first_qualifying_action_can_be_several_pages_back(self):
        with h.database(self.root,True) as db:
            topic=self.topic(db,length=37)
            self.entry(db,topic,1,op="start")
            self.entry(db,topic,2,["material.read"],effect="open")
            for rev in range(3,38):
                sid="trial" if rev%2 else "another"
                self.entry(db,topic,rev,["material.read"],"supports",sid,when=NOW-rev)
        path=self.root/"personal-history-v1.sqlite"
        digest=sha256(path.read_bytes()).digest()
        entries={}
        offset=0
        while True:
            value=self.read(topic,offset)
            self.assertEqual(value["practice"]["independent_sessions"],2)
            for event in value["history"]:
                key=event["revision"]
                self.assertNotIn(key,entries)
                entries[key]=event["practice_evidence"]
            if value["next_offset"] is None:break
            offset=value["next_offset"]
        self.assertEqual(sorted(entries),list(range(1,38)))
        self.assertEqual(sorted(i for i,x in entries.items() if x["adds_session"]),[3,4])
        self.assertEqual(sum(x["supports"] for x in entries.values()),35)
        self.assertEqual(entries[37]["reason"],"same_session")
        self.assertEqual(self.read(topic,5)["history"][0]["practice_evidence"],entries[32])
        self.assertEqual(self.read(topic,37)["history"],[])
        self.assertEqual(sha256(path.read_bytes()).digest(),digest)
        RESULT.update(revisions=len(entries),pages=offset//8+1)

    def test_support_and_session_increments_are_separate(self):
        with h.database(self.root,True) as db:
            topic=self.topic(db,length=2)
            self.entry(db,topic,1,["material.read"],op="start")
            self.entry(db,topic,2,["material.read"],"supports")
        value=self.read(topic)
        later,first=[x["practice_evidence"] for x in value["history"]]
        self.assertEqual((first["adds_session"],first["supports"]),(True,False))
        self.assertEqual((later["adds_session"],later["supports"]),(False,True))
        self.assertEqual(value["practice"]["independent_sessions"],1)
        self.assertTrue(value["practice"]["supported"])

    def test_revision_uses_its_own_period_and_method(self):
        with h.database(self.root,True) as db:
            topic=self.topic(db,length=5)
            self.entry(db,topic,1,["material.read"],op="start")
            self.entry(db,topic,2,["material.read"],"challenges")
            db.execute("UPDATE topics SET cycle=2 WHERE id=?",(topic,))
            db.execute("INSERT INTO practice_v1 VALUES(?,2,'check_work',NULL,NULL)",(topic,))
            self.entry(db,topic,3,["check.passed"],op="revise",period=2)
            self.entry(db,topic,4,["check.passed","check.failed","check.recovered"],"supports",period=2)
            self.entry(db,topic,5,op="pause",period=2)
        history=self.read(topic)["history"]
        self.assertNotIn("practice_evidence",history[0])
        mixed,new,old,start=[x["practice_evidence"] for x in history[1:]]
        self.assertEqual(mixed["reason"],"mixed_checks")
        self.assertEqual(old["reason"],"counterexample")
        self.assertTrue(new["current_period"] and new["adds_session"])
        self.assertFalse(start["current_period"] or old["current_period"])
        self.assertEqual((start["method"],new["method"]),("read_material","check_work"))

    def test_no_sibling_or_session_identity(self):
        with h.database(self.root,True) as db:
            source=self.topic(db)
            topic=self.topic(db)
            db.execute("UPDATE topics SET title='另一个话题的隐私' WHERE id=?",(source,))
            sid="no-plaintext-session"
            self.visit(db,source,sid,NOW-855)
            self.entry(db,topic,1,["material.read"],op="start",sid=sid)
        result=self.read(topic)
        evidence=result["history"][0]["practice_evidence"]
        self.assertEqual(evidence["reason"],"prompted")
        self.assertEqual(set(evidence),FIELDS)
        for word in (str(NOW-855),sid,_key(sid).hex(),source,"另一个话题的隐私",_key("private",source,sid).hex()):
            self.assertNotIn(word,str(result))
        directory=h.inspect(self.root,dict(op="list"),"viewer")
        self.assertNotIn("practice_evidence",str(directory))

    def test_non_method_and_untracked_topics(self):
        with h.database(self.root,True) as db:
            topics=[]
            for method,category in ((None,"interest"),(None,"method"),("unknown","method")):
                topic=self.topic(db,method,category)
                topics.append(topic)
                self.entry(db,topic,1,["material.read"],op="start")
        for topic in topics:
            result=self.read(topic)
            self.assertIsNone(result["practice"])
            self.assertNotIn("practice_evidence",str(result))

    def test_pre_practice_and_legacy_indexes(self):
        with sqlite3.connect(":memory:") as legacy:
            empty=[dict(revision=1,period=1,op="start")]
            p.decorate(legacy,dict(id="test",category="method",cycle=1),empty)
            self.assertNotIn("practice_evidence",empty[0])
        legacy.close()
        with h.database(self.root,True) as db:
            topic=self.topic(db)
            self.entry(db,topic,1,["material.read"],op="start")
        before=self.read(topic)
        with h.database(self.root,True) as db:
            db.execute("DROP INDEX practice_entry_sessions")
            db.execute("DROP INDEX practice_by_session")
        self.assertEqual(before,self.read(topic))

    def test_hints_are_scoped(self):
        for text in ("这条做法为什么没算独立尝试？","哪几次算作独立会话？","这项做法算不算受过提示？"):
            self.assertIn("practice_evidence",e.invitation(text,"conversation"))
        for text in ("别翻旧记录，这项做法怎么算？","只给这串追问的统计。哪次算独立尝试？",
                     "天气怎么样？","请解释这项工程。"):
            self.assertNotIn("practice_evidence",e.invitation(text,"conversation"))
        self.assertIn("practice_evidence",h.inspect(None,dict(op="help",about="read"),"unused")["rules"])


if __name__=="__main__":
    result=unittest.main(verbosity=2,exit=False).result
    if not result.wasSuccessful():raise SystemExit(1)
    print("PRACTICE_EVIDENCE_RESULT "+json.dumps(RESULT))
