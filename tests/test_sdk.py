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

    def test_languages_and_sources(self):
        from importlib import import_module
        help_table=import_module("what-shaped-me.localized").HELP
        editions={}
        topics={}
        for lang,text in (("zh","这几篇短文有哪些？"),("en","Which articles can I read?"),("ja","どの短文が読めますか？")):
            self.begin("multi",text)
            cards=self.host.call_tool("what_shaped_me_read")["items"]
            self.assertEqual(len(cards),6)
            for c in cards:
                card=self.host.call_tool("what_shaped_me_read",{"article":c["id"]})
                self.assertEqual(c["title"],card["title"])
                editions[lang,c["id"]]=card
            if lang!="zh":
                self.assertEqual(len(help_table),25)
                self.assertIn("groups",self.journal("help")["result"])
                for op,strings in help_table.items():
                    guide=self.journal("help",about=op)["result"]
                    self.assertEqual(guide["purpose"],strings[0 if lang=="en" else 2])
                    if lang=="en":
                        self.assertNotRegex(json.dumps(guide,ensure_ascii=False),"[一-鿿]")
            wave=editions[lang,"way_wave"]
            topics[lang]=self.journal("start",category="interest",title="原始内容",thought="そのまま",
                                      source_ref=wave["source_ref"])["result"]["id"]
            self.finish()
        self.assertEqual(len(set(c["edition_sha256"] for c in editions.values())),18)
        self.begin("multi","Review these sources.")
        for lang,topic in topics.items():
            card=editions[lang,"way_wave"]
            result=self.journal("source",id=topic,entry_revision=1)["result"]
            self.assertEqual(result["body"],card["body"])
            self.assertIn("原始内容",json.dumps(self.journal("read",id=topic),ensure_ascii=False))
            args={"article":card["id"],"edition_sha256":card["edition_sha256"]}
            self.assertEqual(self.host.call_tool("what_shaped_me_read",args)["body"],card["body"])
            args["article"]="way_pine"
            self.assertIn("error",self.host.call_tool("what_shaped_me_read",args))
        self.finish()

    def test_casual_first_turn_does_not_prompt_recall(self):
        for sid,msg in (("zh","我倒是挺爱吃香菜的，你呢？"),
                        ("en","What if we just order Thai and call it a night?"),
                        ("ja","やっぱり冬はこたつにみかんだね。")):
            hooks=self.begin(sid,msg)
            self.assertFalse(any(hooks))
            self.finish()

    def test_previous_editions_stay_readable(self):
        from hashlib import sha256
        archive=import_module("what-shaped-me.prior_editions")
        for old,text in ((archive.EN,"Could you please read an essay?"),(archive.JA,"短文を選んでくれる？")):
            self.begin("editions",text)
            for key,entry in old.items():
                args={"article":key,"edition_sha256":sha256(entry[-1].encode()).hexdigest()}
                card=self.host.call_tool("what_shaped_me_read",args)
                self.assertEqual((card["title"],card["body"]),(entry[0],entry[-1]))
                active=self.host.call_tool("what_shaped_me_read",{"article":key})
                self.assertNotEqual(active["edition_sha256"],card["edition_sha256"])
            self.finish()

    def test_journal_receipts_in_context(self):
        for key,text,phrase in (("zh","记在日记里","自动保存"),("en","Start a journal entry","automatically"),
                                ("ja","日記に書いてね","自動で保存")):
            self.assertTrue(any(self.begin(key,text)))
            result=self.journal("start",category="interest",title="Test")["result"]
            self.assertTrue(result["pending_completion"])
            self.assertIn(phrase,result["save_note"])
            self.finish(interrupted=True)
        self.begin("verify","Review")
        self.assertEqual(self.journal("list")["result"]["items"],[])
        self.finish()

    def test_session_language_and_controls(self):
        for sid,text in (("zh","你好"),("en","Hello"),("ja","こんにちは")):
            self.begin(sid,text)
            title=self.read()["title"]
            self.finish()
            control=self.begin("same","WSM language "+sid)
            self.assertEqual(len(control),1)
            self.assertEqual(control[0]["action"],"block")
            self.assertIn({"en":"English","ja":"日本語","zh":"中文"}[sid],control[0]["message"])
            self.assertIn("error",self.read())
            self.assertIn("error",self.journal("start",category="interest",title="hello"))
            self.finish()
            self.begin("same","Read an essay." if sid!="en" else "読んでください")
            self.assertEqual(self.read()["title"],title)
            self.finish()
            self.begin(sid,"123")
            self.assertEqual(self.read()["title"],title)
            self.finish()
        self.assertEqual(self.begin("same","来路语言 自动")[0]["action"],"block")
        self.finish()
        self.begin("same","读一读中文短文")
        self.assertIn("富士",self.read()["title"])
        self.assertEqual(self.journal("list")["result"]["items"],[])
        self.finish()

    def test_privacy_in_other_languages(self):
        self.begin("scope","Add a thought to my journal.")
        topic=self.journal("start",title="Synthetic",category="interest",thought="Canary message")["result"]["id"]
        self.finish()
        self.begin("scope","WSM language ja")
        self.finish()
        for message in ("Do not record this turn.","Don't save this conversation.",
                        "Please do not store this in my journal.","Don't remember this.",
                        "Do not save this to memory.","日記に書かないで","この会話を記録しないでください。","这轮不要记录。"):
            self.begin("scope",message)
            self.assertNotIn("source_ref",self.read(),message)
            self.assertIn("error",self.journal("start",category="interest",title="x"),message)
            self.finish()
        for message in ("Do not recall my previous conversations.","Don't read my old journal entries.",
                        "Please do not access my previous notes.","Do not use my memories.",
                        "Don't look at my previous records.","古い記録を開かないで","履歴を参照しないで","这轮不要回忆。"):
            self.begin("scope",message)
            value=self.journal("read",id=topic)
            self.assertIn("error",value,message)
            self.assertNotIn("Canary message",json.dumps(value))
            self.finish()
        self.begin("scope","Review")
        self.assertEqual(len(self.journal("list")["result"]["items"]),1)
        self.finish()

    def test_japanese_invitation_and_followup(self):
        # A trial generated after two independent sessions must still be
        # counted as a plugin cue when the conversation switches languages.
        text="自由に探索して、方向は任せます。"
        topic=self.record("ja1",text)
        self.record("ja2",text,topic)
        self.assertTrue(any(self.begin("en3","Go explore, you choose.")))
        row=self.journal("read",id=topic)["result"]
        self.assertEqual(row["practice"]["independent_sessions"],2)
        self.read()
        self.journal("revisit",id=topic,base_revision=2,effect="supports",thought="Another try")
        self.finish()
        self.begin("ja4","振り返って")
        row=self.journal("read",id=topic)["result"]
        self.assertEqual(row["history"][0]["practice_evidence"]["reason"],"prompted")
        self.assertEqual(row["practice"]["independent_sessions"],2)
        self.finish()

    def test_translated_attribution(self):
        for n,(text,count) in enumerate((("Please read this article.",0),("この記事を読んでください。",0),
                ("Read something. You choose the article.",0),("何か読んで。記事は自分で選んでください。",0),
                ("Go explore, the direction is up to you.",2))):
            topic=self.record(str(n)+"a",text)
            self.record(str(n)+"b",text,topic)
            self.begin(str(n)+"c","Review")
            result=self.journal("read",id=topic)["result"]
            self.assertEqual(result["practice"]["independent_sessions"],count,text)
            self.finish()


if __name__=="__main__":
    unittest.main(verbosity=2)
