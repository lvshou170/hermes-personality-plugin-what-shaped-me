"""Cross-language rules run independently of presentation and without a model."""
from concurrent.futures import ThreadPoolExecutor
import unittest

from behavior_layer import (languages, recording_scope, recall_scope, lookup_scope,
                            pause_scope, choice_origin, evolution_native, reading_room)


class Languages(unittest.TestCase):
    def test_mode(self):
        for phrase, mode in (("来路语言 中文","zh"),("来路语言 英语","en"),
                             ("来路 言語を日本語に変更して","ja"),("来路 言語 自動","auto"),
                             ("Set What Shaped Me language to English.","en"),
                             ("WSM language auto","auto"),("WSM language ja","ja"),
                             ("WSM language en","en"),("WSM language zh","zh")):
            self.assertEqual(languages.command(phrase),mode,phrase)
        for text in ('"WSM language ja"', "Translate WSM language en", "来路语言 中文。不要记录",
                     "来路言語 中文 and save", "WSM language de", "「来路语言 英语」", None):
            self.assertIsNone(languages.command(text))
        cache=languages.Languages()
        for text, lang in (("读一读 Hello World。","zh"), ("日本語でお願いします。","ja"),
                           ("🗻","ja"),("Please explain 来路 in English.","en"),
                           ("https://example.org/page","en"),("「英語で」是什么意思？","zh"),
                           ("Please translate 「日本語です」","en"),("今日は何を読む？","ja"),("了解","ja"),("去探索","zh")):
            self.assertEqual(cache.select(1,message=text),lang,text)
        self.assertEqual(cache.select(1,mode="zh"),"zh")
        self.assertEqual(cache.select(1,message="Good morning"),"zh")
        self.assertEqual(cache.select(1,mode="auto"),"en")
        self.assertEqual(cache.current(2),"zh")
        with self.assertRaises(ValueError):
            cache.select(2,mode="bad")

    def test_isolation(self):
        cache=languages.Languages()
        def choose(i):
            key=(str(i%2),i//2)
            mode=languages.CODES[i%3]
            cache.select(key,mode=mode)
            return cache.select(key,message="你好")==mode
        with ThreadPoolExecutor(max_workers=8) as pool:
            self.assertTrue(all(pool.map(choose,range(256))))
        for i in range(513):
            cache.select(i,mode="en")
        self.assertEqual(cache.get(("1",0)),("auto","zh"))

    def test_write(self):
        for text in ("Do not record this turn.","Don’t save this conversation.",
                     "Please do not store this in my journal.", "Don't remember this.",
                     "Do not save this to memory.", "Do not log my message.",
                     "Please don't write this down.", "Keep this off the record.",
                     "This is off the record.", "Never keep a copy of this conversation.",
                     "No journal entries please.", "Do not add this to your memory.",
                     "この会話は記録しないでください。","日記に書かないで","保存しないで",
                     "今の話を覚えないで","メモを取らないで","記憶に残さないで",
                     "この内容を記憶しないでください。","今回は記録せずに話して。",
                     "请读读，please don't record this.","Let's talk. 这轮不要记录。",
                     "x"*100000+" 記録しないで。"):
            self.assertTrue(recording_scope.refused(text),text[-70:])
        for text in ("Please save this conversation.", "Don't save the picture.",
                     "記録してください","この記録を読まないで","Explain 'do not record this turn'.",
                     "「記録しないで」を英語にしてください", "Don't forget to record this."):
            self.assertFalse(recording_scope.refused(text),text)

    def test_recall(self):
        for text in ("Do not recall my previous conversations.","Don't read my old journal entries.",
                     "Please do not access my previous notes.","Do not use my memories.",
                     "Don't look at my previous records.","Never bring up past chats.",
                     "Don't check my history.","Please don't refer to earlier messages.",
                     "過去の会話を思い出さないで","履歴を参照しないで","前のメモを読まないで",
                     "古い記録を開かないで","以前の日記を使わないで","記憶を呼び出さないで",
                     "请继续。Do not recall my memories.","Hello. 这轮不要回忆。",
                     "Answer in English. 過去の記録を見ないで。"):
            self.assertTrue(recall_scope.refused(text),text)
        for text in ('Explain "Do not recall my previous conversations."',"Please read previous notes.",
                     "「前のメモを読まないで」の意味は？","記録しないで","Don't open that website."):
            self.assertFalse(recall_scope.refused(text),text)
        for fn in (recording_scope.refused,recall_scope.refused):
            self.assertTrue(fn("x"*131073))

    def test_combined_and_split(self):
        for text in ("Do not record or recall this conversation.", "Don't recall or save my chat.",
                     "No recording or recall.", "記録も参照もしないで。",
                     "Do not save this. 前の会話を参照しないで。"):
            self.assertTrue(recording_scope.refused(text), text)
            self.assertTrue(recall_scope.refused(text), text)
        for text in ("Don't save my previous conversation.", "Please don't make a record of this.",
                     "この会話を保存したり、記録したりしないでください。", "この会話だけにしてください"):
            self.assertTrue(recording_scope.refused(text), text)
        self.assertTrue(recall_scope.refused("今までの会話を参照しないで。"))
        self.assertTrue(recording_scope.refused([{"type":"text","text":"Do not"},
                                                 {"type":"text","text":"save this conversation."}]))
        self.assertTrue(recall_scope.refused([{"type":"text","text":"過去の会話を"},
                                              {"type":"text","text":"参照しないで"}]))

    def test_limited(self):
        for text in ("Only verify the source. No original text.", "出典の照合だけ。原文は表示しないで。"):
            scope=lookup_scope.classify(text)
            self.assertEqual(scope.limited_to,{"source"},text)
            self.assertTrue(scope.readonly)
            self.assertIsNotNone(scope.restrict_read({"op":"read"}))
        for text in ("Just show paused topics. Do not resume.","保留中の話題の一覧だけ。再開しないで。"):
            scope=pause_scope.classify(text)
            self.assertIn("resume",scope.denied)
            self.assertEqual(scope.view,"paused")
        for text in ("Read-only, no changes.","閲覧のみ、変更しないで。"):
            self.assertTrue(lookup_scope.classify(text).readonly)

    def test_attribution(self):
        for text,topic,method in (
                ("Read something. You choose the article.","open_invitation","user_directed"),
                ("何か読んで。記事は自分で選んでください。","open_invitation","user_directed"),
                ("Go explore, the direction is up to you.","open_invitation","open_invitation"),
                ("自由に探索して、方向は任せます。","open_invitation","open_invitation"),
                ("Please read this article.","user_directed","user_directed"),
                ("この記事を読んでください。","user_directed","user_directed"),
                ("続けて。","unknown","unknown")):
            c=choice_origin.from_turn({"text":text},text)
            self.assertEqual((c.topic,c.method("read_material")),(topic,method),text)

    def test_pointing_back_to_an_essay(self):
        # A direct request to reopen a particular essay is not self-selection.
        for msg in ("もう一度その短文を開いて、興味を持ったことを日記に書いて。",
                    "その短文をもう一度開いて。", "さっきの記事も開いてください。",
                    "このエッセイを読んで。", "Reopen that essay and start a new entry.",
                    "Re-open this short article.", "Reread the essay."):
            choice=choice_origin.from_turn({"text":msg},msg)
            self.assertEqual(choice.topic,"user_directed",msg)
            self.assertEqual(choice.method("read_material"),"user_directed",msg)
        text="好きな短文を開いて。"
        choice=choice_origin.from_turn({"text":text},text)
        self.assertEqual(choice.topic,"open_invitation")
        self.assertEqual(choice.method("read_material"),"user_directed")

    def test_specific_followup(self):
        for msg in ("Look up the entry you just wrote.", "Add a follow-up to the same entry.",
                    "さっきの日記を読み返して。", "同じ項目に追記して。"):
            self.assertEqual(choice_origin.from_turn({"text":msg},msg).topic,"user_directed",msg)
        for msg in ("Pick an entry yourself.", "好きな日記を選んで。"):
            self.assertNotEqual(choice_origin.from_turn({"text":msg},msg).topic,"user_directed",msg)

    def test_work_cues(self):
        from behavior_layer.behavior_core import classify_mode
        for txt in ("Run the tests.","Run the checks","テストを実行して。","运行测试"):
            self.assertEqual(classify_mode(txt,source="direct_user"),"work",txt)
            self.assertEqual(classify_mode(txt,source="agent"),"reference",txt)

    def test_shared_han_words(self):
        from behavior_layer.behavior_core import classify_mode
        from behavior_layer.experience import activity_of
        for txt,activity in (("不用探索。","exploration"),("别再修正自评了","conversation"),
                             ("不用探索之前的草稿。","creative_work")):
            self.assertEqual(classify_mode(txt,source="direct_user"),"chat")
            self.assertEqual(activity_of(txt),activity)
        self.assertEqual(classify_mode("自由に探索して。",source="direct_user"),"explore")
        self.assertEqual(classify_mode("修正してください。",source="direct_user"),"work")

    def test_preferences(self):
        f=evolution_native.future_request
        expected=f("以后工作时，改为先列计划")
        self.assertTrue(expected["renew"])
        for text in ("From now on, for work, switch to outlining first.","今後、仕事では先に計画を立てるように変更して"):
            self.assertEqual(f(text),expected)
            self.assertIsNone(f("「"+text+"」"))
            self.assertIsNone(f(text+" and do more"))
        for text in ("From now on, for chat, switch to outlining first.", "今後、仕事では先に試すかもしれない"):
            self.assertIsNone(f(text))
        g=evolution_native.explicit_feedback
        for text in ("Growth feedback: work: I prefer testing first.","成長フィードバック：仕事では先に試すのを希望します。"):
            self.assertEqual(g(text),g("成长反馈：工作我喜欢先试再说"))
            self.assertIsNone(g('"'+text+'"'))

    def test_editions(self):
        self.assertEqual(reading_room.all_editions([]),())
        cards=[c for lang in languages.CODES
               for c in reading_room.catalogue([],include_builtin=True,language=lang)]
        self.assertEqual(len(cards),18)
        self.assertEqual(len({c["edition_sha256"] for c in cards}),18)
        self.assertEqual(len({c["id"] for c in cards}),6)

    def test_citation_archive_only(self):
        from hashlib import sha256
        from behavior_layer import prior_editions
        all_cards=reading_room.all_editions([],include_builtin=True)
        self.assertEqual(len(all_cards),30)
        self.assertEqual(len({c["edition_sha256"] for c in all_cards}),30)
        for lang,old in (("en",prior_editions.EN),("ja",prior_editions.JA)):
            shelf=reading_room.catalogue([],include_builtin=True,language=lang)
            self.assertEqual(len(shelf),6)
            for card in shelf:
                key=card["id"]
                raw=old[key][-1]
                digest=sha256(raw.encode()).hexdigest()
                self.assertNotEqual(card["body"],raw)
                found=[c for c in all_cards if (c["id"],c["edition_sha256"])==(key,digest)]
                self.assertEqual([c["body"] for c in found],[raw])
        local=dict(all_cards[0],body="Custom",title="Custom",edition_sha256="a"*64)
        available=reading_room.all_editions([local])
        self.assertEqual([r for r in available if r["id"]==local["id"]],[local])

    def test_ways_to_ask(self):
        for phrase,mode in (("来路，切回中文","zh"),("来路、英語にして","en"),
                            ("来路、日本語でお願いします。","ja"),("来路を自動判定に戻して","auto"),
                            ("Switch What Shaped Me to Japanese.","ja"),("Please set WSM to English","en")):
            self.assertEqual(languages.command(phrase),mode)
            self.assertIsNone(languages.command("「"+phrase+"」"))
            self.assertIsNone(languages.command(phrase+" and save this"))
        for sentence in ("日本語にして","Translate to English","帮我翻译成中文","来路について教えて"):
            self.assertIsNone(languages.command(sentence))

    def test_register_and_quotes(self):
        from behavior_layer.phrasing import cue
        for lang,a,b in (("ja","この短文、どう思うかな？","この短文についてお聞かせいただけますか。"),
                         ("en","Hey, what's your take on this essay?","Could you please discuss this essay?"),
                         ("zh","这篇短文，随便聊聊呗","麻烦您点评一下这篇短文")):
            self.assertTrue(cue(a,lang) and cue(b,lang))
            self.assertNotEqual(cue(a,lang),cue(b,lang))
            self.assertNotIn("TESTSECRET",cue(a+" TESTSECRET",lang))
            self.assertFalse(cue("「"+a+"」",lang))
        self.assertFalse(cue("Please translate this essay verbatim.","en"))
        self.assertFalse(cue("What do you think of this essay?","ja"))
        self.assertFalse(cue("題名だけ教えて","ja"))
        self.assertFalse(cue("x"*131073,"en"))

    def test_requested_register_beats_polite_wording(self):
        from behavior_layer.phrasing import cue
        for lang,question,easy,formal in (
            ("ja","この短文、どう思う？","敬語なしでお願いします。","タメ口はやめて。"),
            ("en","Could you please discuss this essay?","Keep it casual.","Keep it formal."),
            ("zh","麻烦您讲讲这篇短文。","口语一点","用书面语"),
        ):
            self.assertNotEqual(cue(question+easy,lang),cue(question+formal,lang))
        self.assertIn("くだけた",cue("この短文、タメ口でお願いします。","ja"))
        self.assertIn("です・ます",cue("ねえ、この短文を丁寧語で紹介して。","ja"))

    def test_casual_speech_does_not_assume_a_previous_position_or_task(self):
        from behavior_layer.phrasing import cue
        for lang, messages in (
            ("zh", ("我倒是挺爱吃香菜的，你呢？", "第一眼就看中这件了。", "记在账上就好。")),
            ("en", ("What if we just order Thai and call it a night?", "I wouldn't mind some tea.",
                    "We have a follow-up appointment.", "Which would you pick, chips or popcorn?")),
            ("ja", ("やっぱり冬はこたつにみかんだね。", "肉まんとあんまん、どっちが好き？", "空気読んでよ。")),
        ):
            for text in messages:
                self.assertEqual(cue(text, lang), "", text)

    def test_reflection_and_listening_are_distinct(self):
        from behavior_layer.phrasing import cue, _MOMENT
        for lang,listen,reflect in (
            ("zh","今天心里堵得慌，你就听我念叨念叨。","你现在还觉得这个主意靠谱吗？"),
            ("en","Can I get something off my chest?","Did you change your mind about that?"),
            ("ja","聞いてほしいことがあるんだけど。","やっぱり、もう一度考え直してくれる？"),
        ):
            self.assertIn(_MOMENT[lang]["listen"],cue(listen,lang))
            self.assertIn(_MOMENT[lang]["reflect"],cue(reflect,lang))
