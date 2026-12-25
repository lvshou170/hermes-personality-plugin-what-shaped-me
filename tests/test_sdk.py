"""Offline workflow via the public Hermes SDK. Uses only disposable fakes."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hermes_sdk import turn
from hermes_sdk.testing import FakeServices, FakeSession, TestHost
from importlib import import_module
plugin = import_module("what-shaped-me").plugin


class Workflow(unittest.TestCase):
    def setUp(self):
        self.chat=FakeSession("demo",source="gui",platform="local")
        self.fake=FakeServices(session=self.chat)
        self.host=self.enterContext(TestHost(plugin,services=self.fake,plugin_id="what-shaped-me"))
        self.n=0

    def begin(self,sid,message):
        self.chat.session_id=sid
        # A TestHost binds its session at construction. Keep a single profile.
        self.host=self.enterContext(TestHost(plugin,services=self.fake,plugin_id="what-shaped-me"))
        self.n+=1
        self.ids={"session_id":sid,"turn_id":"test-"+str(self.n),"platform":"local"}
        self.text=message
        return self.host.fire_hook(turn.before_start,dict(self.ids,user_message=message,
                                   conversation_history=[],is_first_turn=True))

    def finish(self,interrupted=False,changed=None):
        self.host.fire_hook(turn.reply_ready,dict(self.ids,user_message=changed or self.text,
                            assistant_response="ok",conversation_history=[]))
        self.host.fire_hook(turn.end,dict(self.ids,completed=not interrupted,
                            failed=False,interrupted=interrupted))

    def journal(self,op,**fields):
        return self.host.call_tool("what_shaped_me_journal",{"op":op,"fields_json":json.dumps(fields)})

    def read(self):
        return self.host.call_tool("what_shaped_me_read",{"article":"way_wave"})

    def record(self,sid,message,topic=None):
        self.begin(sid,message)
        card=self.read()
        self.assertFalse(card["external_page_opened"])
        if not topic:
            proposal=self.journal("start",title="Light",category="method",
                                  practice="read_material",source_ref=card["source_ref"])
        else:
            proposal=self.journal("revisit",id=topic,base_revision=1,effect="supports",
                                  thought="Useful",source_ref=card["source_ref"])
        self.assertIn("result",proposal)
        self.assertTrue(proposal["result"]["pending_completion"])
        self.finish()
        return proposal["result"]["id"]

    def test_reading_and_revision(self):
        self.begin("a","你自己挑")
        self.assertEqual(len(self.host.call_tool("what_shaped_me_read")["items"]),6)
        self.assertIn("result",self.journal("help",about="start"))
        self.assertIn("error",self.journal("start",title="x",category="interest",source_ref="a"*24))
        self.finish()
        topic=self.record("b","去探索")
        self.record("c","去探索",topic)
        self.assertTrue(any(self.begin("d","去探索")))
        row=self.journal("read",id=topic)["result"]
        self.assertEqual(row["practice"]["independent_sessions"],2)
        self.assertEqual(row["practice"]["phase"],"trial")
        self.assertIn("body",self.journal("source",id=topic,entry_revision=1)["result"])
        self.read()
        self.journal("revisit",id=topic,base_revision=2,effect="supports",thought="Read again")
        self.finish()
        self.begin("e","再想想")
        row=self.journal("read",id=topic)["result"]
        self.assertEqual(row["history"][0]["practice_evidence"]["reason"],"prompted")
        self.assertEqual(row["practice"]["independent_sessions"],2)
        self.journal("revise",id=topic,base_revision=3,thought="New idea",practice="read_material")
        self.finish()
        self.begin("f","回看")
        row=self.journal("read",id=topic)["result"]
        self.assertEqual(row["practice"]["independent_sessions"],0)
        self.assertEqual(len(row["history"]),4)
        self.finish()

    def test_sdk_help_and_boundaries(self):
        self.begin("a","去探索")
        for about, key, value in (("start","practice","read_material"),("audit","source_kind","material")):
            data=self.journal("help",about=about)["result"]
            self.assertEqual(data["choices"][key],[value])
            self.assertEqual(json.loads(data["examples"][-1]["fields_json"])[key],value)
        self.assertIn("error",self.journal("start",title="x",category="method",practice="read_notes"))
        self.assertIn("error",self.journal("audit",source_kind="notes"))
        self.finish()

    def test_invitation_and_unrelated_turns(self):
        for i, message in enumerate(("去读点东西，文章你挑。","早啊")):
            topic=self.record(str(i)+"a",message)
            self.record(str(i)+"b",message,topic)
            self.begin(str(i)+"c","回看")
            row=self.journal("read",id=topic)["result"]
            self.assertEqual(row["practice"]["independent_sessions"],i*2)
            self.finish()

    def test_directed(self):
        topic=self.record("a","请读《把富士山画小》")
        self.record("b","读这一篇 way_wave",topic)
        self.assertFalse(any(self.begin("c","去探索")))
        row=self.journal("read",id=topic)["result"]
        self.assertEqual(row["practice"]["independent_sessions"],0)
        self.assertEqual(row["practice"]["phase"],"waiting")
        self.finish()

    def test_opt_out_and_interruption(self):
        self.begin("a","这轮不要记录。")
        self.assertNotIn("source_ref",self.read())
        self.assertIn("error",self.journal("start",category="interest",title="x"))
        self.finish()
        for i in range(2):
            self.begin("b","go")
            self.journal("start",category="interest",title="x")
            self.finish(interrupted=(i==0),changed="这轮不要记录" if i else None)
        self.begin("c","这轮不要回忆。")
        self.assertIn("error",self.journal("list"))
        self.finish()
        self.begin("d","查询")
        self.assertEqual(self.journal("list")["result"]["items"],[])
        self.finish()

    def test_no_foreign_context_or_unbound_calls(self):
        self.assertIn("error",self.journal("list"))
        self.chat.source="cron"
        self.begin("a","go")
        self.assertIn("error",self.read())
        self.finish()

    def test_duplicate_and_invalid_fields(self):
        self.begin("a","go")
        self.assertIn("error",self.journal("start",category="interest",title="x",origin="open_invitation"))
        self.assertIn("result",self.journal("start",category="interest",title="x"))
        self.assertIn("error",self.journal("start",category="interest",title="y"))
        self.finish()


if __name__=="__main__":
    unittest.main(verbosity=2)
