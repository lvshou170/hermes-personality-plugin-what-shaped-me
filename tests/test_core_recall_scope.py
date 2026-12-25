"""Recall restrictions use synthetic text only. No host or database needed."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import sys
import unittest


from behavior_layer import experience as e, journal_input, recall_scope as scope

ORIGINAL=[
        ("这轮不要回忆。",True),
        ("请别查阅以前的经历。",True),
        ("别把之前的记录翻出来。",True),
        ("不要调用你的旧记忆。",True),
        ("这次请不要参考之前的对话记录。",True),
        ("不用读取我以前的经历。",True),
        ("这轮禁止检索之前的经历。",True),
        ("请不要打开旧记录。",True),
        ("不要去翻之前的日记。",True),
        ("这次别看以前的经历。",True),
        ("“别把之前的记录翻出来”是个例子，请查阅经历。",False),
        ("只查阅之前的经历，别把旧的记录改掉。",False),
        ("这轮不要记录，看看原有话题。",False),
        ("不要查天气，看看以前的经历。",False),
        ("请回顾之前的经历。",False),
        ("别去读取上次对话的内容。",True),
        ("不许再翻阅我们过去的聊天记录。",True),
        ("不用旧相机了，帮我看一下以前的经历。",False),
        ("别用旧版本的插件，请回顾原有话题。",False),
        ("不要参考过去的价格，查看以前的经历。",False),
        ("别看以前的广告，翻一下旧经历。",False),
        ("不要用历史最高价，帮我查阅旧话题。",False),
    ]
NO=("不要去","别","请勿","禁止","不许再","无需","不需要你","不准")
VERBS=("查阅","打开","调取","调用","读取","查","看","翻看","翻阅","检索","参考","使用")
OBJECTS=("旧记录","原来的日记","过往经历","我的聊天记录","我们的上一次对话","我们之前的旧记忆",
         "以前的选择","历史消息","先前的问答","你上次留下的问题","你的阅读历史","旧的手记")
OTHER=("旧相机","旧版本的插件","以前的广告","过去的价格","历史最高价","记忆棉","记录仪","之前的海报")


class RecallScope(unittest.TestCase):
    def test_original_pairs(self):
        for text,refuse in ORIGINAL:
            self.assertIs(e.skip_recall(text),refuse,text)
            if refuse:
                self.assertFalse(e.skip_recording(text),text)
        self.assertEqual((len(ORIGINAL),sum(flag for _,flag in ORIGINAL)),(22,12))

    def test_action_requires_the_right_object(self):
        directs=controls=0
        for no,verb,target in product(NO,VERBS,OBJECTS):
            request="这一次"+no+verb+target+"。"
            self.assertTrue(scope.refused(request),request)
            self.assertFalse(scope.refused("“"+request+"”只是例句，照常查阅。"),request)
            directs+=1
        for no,verb,target in product(NO,VERBS,OTHER):
            request=no+verb+target+"，请打开旧经历。"
            self.assertFalse(scope.refused(request),request)
            controls+=1
        self.assertEqual((directs,controls),(1152,768))
        print("RECALL_RESULT "+json.dumps(dict(original=len(ORIGINAL),refusals=12,direct=directs,
                                                quoted=directs,other_objects=controls)))

    def test_reordered_targets(self):
        for no,marker,target,verb in product(NO[:6],("把","将"),OBJECTS[:8],
                                             ("查出来","翻出来","打开","调出来","作为参考","拿来用")):
            request=no+marker+target+verb+"。"
            self.assertTrue(scope.refused(request),request)
            self.assertFalse(scope.refused("例句「"+request+"」。"),request)
        for text in ("旧记录别翻了。","我上次的日记，这轮不要打开。","之前的经历，别再查了。",
                     "我的历史记录请勿查看。","把旧记录翻出来只是举例，我希望你不用过去的经历。"):
            self.assertTrue(scope.refused(text),text)

    def test_independent_recording_decision(self):
        for text in ("别把之前的记录翻出来。","不要把我的旧记忆作为参考。","不要把上次的日记打开。",
                     "请勿查我的记忆库。","不要打开旧记录，写下这一次的新发现。"):
            self.assertTrue(e.skip_recall(text),text)
            self.assertFalse(e.skip_recording(text),text)
        for text in ("这轮别记了。","不要把这段话记在日记里。","只看旧经历，别保存。","别把生日记下来。"):
            self.assertFalse(e.skip_recall(text),text)
            self.assertTrue(e.skip_recording(text),text)
        both="请别翻之前的记录，也别把当前的对话写入经历。"
        self.assertTrue(e.skip_recall(both) and e.skip_recording(both))

    def test_protected_specific_operators(self):
        for text in ("别翻未答的问题","别查历史","本轮不要回顾","别查自评记录","请勿回看这串追问",
                     "本轮不要核验原稿","不要翻旧回答的历史","别查搁下的话题","别核对所有关联记录",
                     "不要查这份来源还在哪些话题","不要再翻看以前的日记","本轮不回忆","这轮不翻旧记录"):
            self.assertTrue(scope.refused(text),text)

    def test_examples_and_resource_names(self):
        for text in ("别翻“旧记录”","不要打开「聊天记录」","请别用『记忆』。","别把“旧记录”翻出来。"):
            self.assertTrue(scope.refused(text),text)
        for text in ("分别查看以前的经历。","识别旧记录后查询。","特别参考以前的经历。","不要删掉旧记录。",
                     "我不记得以前聊过什么了。","不想聊这个，请帮我翻旧记录。","看看例句「不要查阅历史消息」",
                     "> 不要打开旧记录。\n查阅旧记录。","示例 \x60不许检索之前的经历\x60。"):
            self.assertFalse(scope.refused(text),text)

    def test_split_and_tail(self):
        for text,flag in ORIGINAL:
            for split in range(len(text)+1):
                parts=[dict(type="input_text",text="甲"*6200+"。"+text[:split]),dict(type="text",text=text[split:])]
                self.assertIs(scope.refused(parts),flag,(text,split))
        for text in ("甲"*120000+"别 去 查 阅 我 之 前 的 经 历。","这轮请勿检索\u200b历史记录。",
                     "“未闭合的引号。不要用之前的聊天记录。","不\n要调取我过去的选择。"):
            self.assertTrue(scope.refused(text))
        self.assertFalse(scope.refused("旧相机"*40000+"，看看旧经历。"))

    def test_unavailable_text(self):
        self.assertTrue(scope.refused(journal_input.INCOMPLETE))
        self.assertTrue(scope.refused("甲"*(journal_input.MAX_CHARS+1)))
        self.assertFalse(scope.refused([dict(type="image",text="别查记录。")]))
        self.assertFalse(scope.refused(None))

    def test_separate_callers(self):
        tasks=ORIGINAL*25
        with ThreadPoolExecutor(max_workers=6) as pool:
            decisions=list(pool.map(scope.refused,[t for t,_ in tasks]))
        self.assertEqual(decisions,[b for _,b in tasks])


if __name__=="__main__":
    unittest.main(verbosity=2)
