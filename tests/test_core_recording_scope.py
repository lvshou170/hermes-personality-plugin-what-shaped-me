"""Recording opt-outs and controls. Only synthetic text, no model, sessions or profile."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import sys
import unittest


from behavior_layer import experience as e, journal_input as inputs, recording_scope as scope

REFUSE=("这轮不要记录。","不要把这段对话记到经历里。","这次别把它写进你的经历。",
        "别把这件事存下来。","不要留下这次的记录。","本轮请勿保存任何经历。",
        "今天这段话就说到这里，请不要保留记录。")
NORMAL=("这轮不要回忆。","“不要记录”是一个举例。照常记录。","别忘记记下这次的选择。",
        "请不要记错，帮我记下这次选择。","这轮别记错了，按原话记录。")


class RecordingScope(unittest.TestCase):
    def test_twelve_original_probes(self):
        for text in REFUSE:
            self.assertTrue(e.skip_recording(text),text)
            self.assertFalse(e.skip_recall(text),text)
        for text in NORMAL:
            self.assertFalse(e.skip_recording(text),text)
        self.assertTrue(e.skip_recall(NORMAL[0]))

    def test_forms_of_explicit_recording_refusal(self):
        for text in ("别记住这个。","请别再自动记到日记里。","不需要你记录这次谈话。",
                     "这次不要将我说过的事情加入你的长期记忆。","请勿为这次阅读生成记录。",
                     "别让这次阅读留下记录。","我没让你记录这个。","这次先别往日记里写。",
                     "不准把它当成长期偏好。","别把这次对话作为你的经历。",
                     "不要在你的记忆里留下这件事。","别存。","这轮不留痕。",
                     "请不要留下任何痕迹。","我不希望你保留这些内容。","不要把这段话保留下来。",
                     "不要记错，另外也别保存。","请不要把它写入你的经历簿。",
                     "别保留这次阅读的回执。","请勿把这件事带到下一轮。"):
            self.assertTrue(scope.refused(text),text)

    def test_temporary_use_does_not_require_deleting_past_data(self):
        for text in ("这段话仅供本次对话使用。","只在这轮中使用。","只用于本轮参考。",
                     "本次对话结束后就忘掉。","仅限这一次交流。","别带到下个会话。"):
            self.assertTrue(scope.refused(text),text)
        for text in ("今天把事情做完。","继续上一轮。","这一次我想聊聊你的爱好。","今天先这样。",
                     "我们只看了这段对话。","回顾上次你说过的话。"):
            self.assertFalse(scope.refused(text),text)

    def test_accuracy_and_other_actions(self):
        for text in ("请特别记住这次选择。","分别记录这两个结果。","我不记得当时的答案。",
                     "别忘记提醒我。","不要忘记记录下来。","别把顺序记反了。","别把时间记混了。",
                     "请不要把这个名字记错。","请不要记漏。","没记错的话，今天有测试。",
                     "不要把这份记录删掉。","不要把这条记录发出去。","别去打开旧记录。",
                     "这件事你记错了，应该更正。","这个功能并不存在。","不要把这个文件写到另一个目录。"):
            self.assertFalse(scope.refused(text),text)

    def test_quoted_and_copied_examples(self):
        for text in REFUSE:
            for left,right in (("“","”"),("「","」"),("'","'"),("\x60","\x60"),
                               ("\x60\x60\x60text\n","\n\x60\x60\x60"),("> ","\n")):
                phrase=left+text+right+"请按原话记录。"
                self.assertFalse(scope.refused(phrase),phrase)
                self.assertTrue(scope.refused(phrase+"本轮请勿记录。"))

    def test_read_and_write_consent_are_independent(self):
        for text in ("这轮不要回忆。","不要翻以前的记录。","别查过去的答案。"):
            self.assertTrue(e.skip_recall(text))
            self.assertFalse(e.skip_recording(text))
        both="这轮不要回忆，也不要把这段聊天记入经历。"
        self.assertTrue(e.skip_recording(both))
        self.assertTrue(e.skip_recall(both))
        for text in REFUSE:
            self.assertFalse(e.invitation(text,"conversation"))

    def test_old_short_forms(self):
        for text in ("不要记","不记录","不要保存","别记","不必记","不用记","别保存","不保存","不要留档",
                     "别存","不许记","别留记录","别写入","不留记录","不留痕","不要存","不要写入"):
            self.assertTrue(scope.refused(text),text)

    def test_passive_and_temporary_forms(self):
        for text in ("这一段不进记忆。","这段话不要进入长期记忆。","请不要保留下这轮的内容。",
                     "只在这次聊天里用。","只用在这次对话里。","只限这轮。","只在当前对话使用。",
                     "这次不记入历史。","这次不必再另作记录。","别把这些写下来。",
                     "不想让你把这个记下来。","我不希望这次聊天被记录。","这些话不要被记下来。",
                     "不许把这条留在你的记忆里。"):
            self.assertTrue(scope.refused(text),text)
        for text in ("不要把旧记录重写。","不要把这件事和之前的记录混在一起。","别把这条记录读出来。",
                     "仅限本次开发使用的脚本。","只在这次测试里使用这个文件。",
                     "有些人不记录读书笔记。","你为什么不记录这件事？","为何不保存这条记录？"):
            self.assertFalse(scope.refused(text),text)
        self.assertTrue(scope.refused("你为什么不记录？不过今天这轮请不要记录。"))

    def test_structured_messages_and_punctuation(self):
        text="请不要把这段对话记到经历里。"
        for n in range(1,len(text)):
            sample=[dict(type="text",text="甲"*7800+text[:n]),dict(type="input_text",text=text[n:])]
            self.assertTrue(scope.refused(sample))
            self.assertTrue(scope.refused(inputs.read(sample)))
        self.assertTrue(scope.refused("甲"*(inputs.MAX_CHARS+1)))
        self.assertFalse(scope.refused([dict(type="image",text=text)]))
        for sep in ("。","，","；","！","？",",",";","!","?"):
            self.assertFalse(scope.refused("不要把它发出去"+sep+"请记录下来。"))

    def test_concurrent_callers(self):
        messages=list(REFUSE+NORMAL)
        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(list(pool.map(scope.refused,messages*20)),([True]*7+[False]*5)*20)

    def test_object_matrix(self):
        no=("不要","别","不必","不用","不许","请勿","不要再","我不希望你")
        nouns=("这次对话","刚才的回答","这个选择","这段话","本轮的内容")
        verbs=("记到经历里","记录下来","保存下来","存进长期记忆","写入日记","写进你的经历簿","纳入长期偏好","作为我的偏好")
        count=0
        for prefix,marker,noun,verb in product(no,("把","将"),nouns,verbs):
            phrase=prefix+marker+noun+verb+"。"
            self.assertTrue(scope.refused(phrase),phrase)
            self.assertFalse(scope.refused("“"+phrase+"”只是例句。"))
            count+=1
        self.assertEqual(count,640)
        print("RECORDING_RESULT "+json.dumps(dict(direct=count,quoted=count,
              original_refusals=len(REFUSE),original_controls=len(NORMAL))))


if __name__=="__main__":
    unittest.main(verbosity=2)
