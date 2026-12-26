"""Recognize requests to leave this exchange out of the journal. Never grant permission."""
import re

from . import journal_input, language_scope

# Limit the distance to a named object. Never jump across an independent clause.
_NEGATIVE = (r"(?:不要|(?<![特分个识区差类])别|请勿|勿|不许|不必|不用|不准|不能|不想|不需要|不希望|"
             r"不允许|不得|禁止|无需|没让|没有让|不愿意|莫要|切勿)")
_ADVERB = r"(?:你|让你|再|先|帮我|给我|替我|特意|主动|自动|继续|另外|另|私下|长期|永久|偷偷|直接|单独|随手|擅自)"
_SPAN = r"[^，。！？；：,!?;:\n]"
# A request to avoid a transcription error does not opt out of recording. Keep looking for
# an independent refusal even if an accuracy request appears in the same sentence.
_ACCURACY = r"(?:错|混|反|漏|岔|丢|差|糊涂|偏|歪|颠倒|不准|得不对)"
_REMEMBER = r"记(?!"+_ACCURACY+r"|录(?:错了|反了|混了|漏了)|者|号)"
_RECORD_ACTION = (r"(?!记(?:录|忆)(?:删|发|给|传|改|拿|读|混|念|重写|展示|打开|分享|公开|清空|清除|里的|中的|"
                  r"翻|查|调|搜|找|用|作为|当成|看|提取|提起|列出|加载|重新翻))"
                  r"(?!(?<=[日笔手])记(?:翻|查|调|搜|找|打开|读|作为|当成|拿|看|提|列出|加载))"+_REMEMBER)
_STORE = r"(?:保存|留存|存档|储存|存储|存入|存到|存进|存下|收录|归档|录入|写入|记载|留档|存(?!在|量))"
_DEST = r"(?:经历(?:库|簿)?|日记|档案|记忆(?:库)?|长期偏好|偏好|笔记|手记|记录(?:里|中)?|历史|日志|回忆)"
_WRITE = r"(?:写(?:进|到|在|下)|加(?:入|到|进)|放(?:入|进|到)|纳入|计入|进入|录到|载入|录进)"
_TRACE = r"(?:留(?:下|着)?|保留|产生|生成|创建|建立|形成|做|作|做成|作为|当作|当成|视为|算作)"
_TRACE_OBJECT = r"(?:记录|回执|痕迹|足迹|存档|档案|记忆|经历|偏好|观察|样本|日志|笔记|手记|备忘|历史)"
# A bare '不记录' is a common short instruction. '不记得' describes recollection.
_SHORT = re.compile(r"(?<!为什么)(?<!为何)(?<!怎么)(?<!有些人)(?<!有的人)(?<!很多人)"
                    r"不(?:记录(?!错了)|保存|存档|留档|留存|留痕|留记录|做记录|作记录|再记录|再保存|"
                    r"(?:写入|记入|记在|存入|进)(?:长期)?"+_DEST+r")")
_DIRECT = re.compile(_NEGATIVE+_ADVERB+r"{0,3}(?:"+_REMEMBER+r"|"+_STORE+r"|留痕|留底)")
_PASSIVE = re.compile(_NEGATIVE+_SPAN+r"{0,24}?被(?:你|自动|长期)?(?:"+_REMEMBER+"|"+_STORE+r")")
# Match “别把这一轮存下来” and “不要将这段话写进你的经历”.
_OBJECT = re.compile(_NEGATIVE+_ADVERB+r"{0,3}(?:把|将)"+_SPAN+r"{1,40}?"
                     r"(?:"+_RECORD_ACTION+r"|"+_STORE+r"|写下来|(?:留在|"+_WRITE+r")"+_SPAN+r"{0,10}?"+_DEST+r")")
_DESTINATION = re.compile(_NEGATIVE+_ADVERB+r"{0,3}(?:"
                          +_WRITE+_SPAN+r"{0,12}?"+_DEST+r"|"
                          r"(?:在|向|往|给|为)"+_SPAN+r"{0,12}?"+_DEST+_SPAN+r"{0,6}?"
                          r"(?:"+_REMEMBER+r"|写|保存|留|存|添加|新增)|"
                          r"(?:把|将)"+_SPAN+r"{1,32}?(?:作为|当作|当成|视为|算作)"+_SPAN+r"{0,10}?"+_TRACE_OBJECT+r")")
_NO_TRACE = re.compile(_NEGATIVE+_ADVERB+r"{0,3}(?:(?:让|为|给|因|因为)"+_SPAN+r"{1,16}?)?"
                       +_TRACE+_SPAN+r"{0,18}?"+_TRACE_OBJECT+
                       r"|"+_NEGATIVE+_ADVERB+r"{0,3}保留下?(?:这段|这次|这轮|本次|本轮|刚才|这些|任何)(?:的)?"
                       r"(?:对话|谈话|聊天|信息|内容|文字|话|数据)|"
                       +_NEGATIVE+r"(?:把|将)"+_SPAN+r"{1,28}?(?:留存|保留下来|保留在|保留到)")
_TURN = r"(?:(?:本|这)(?:一)?(?:轮|次)(?:的)?(?:会话|对话|聊天|交流|谈话)?|当前(?:会话|对话|聊天))"
_TRANSIENT = re.compile(r"(?:仅限|仅供|只限|只供)(?:于)?"+_TURN+r"(?:内|中|里|使用|参考|有效|[，,。！？!?；;]|$)"
                        r"|(?:只|仅)(?:在|用于|用在)"+_TURN+r"(?:里|内|中)?(?:使用|生效|有效|参考|记住|保留|用|[，,。！？!?；;]|$)"
                        r"|(?:聊完|说完|本轮结束|这轮结束|对话结束)(?:后|了)?(?:就|请)?(?:忘掉|忘了|不保留|别留|不要保存)"
                        r"|(?:别|不要|不用|请勿)(?:把|将)?"+_SPAN+r"{0,18}?(?:带到|带入|留到|延续到)(?:下次|下一轮|下轮|下个会话)")


def refused(message):
    request=journal_input.read(message)
    if not request.complete:
        return True
    text=request.text
    if (language_scope.refuses(text, write=True) or
            (request.spaced and language_scope.refuses(request.spaced, write=True))):
        return True
    if not text:
        return False
    return any(rule.search(text) for rule in
               (_SHORT,_DIRECT,_OBJECT,_DESTINATION,_NO_TRACE,_TRANSIENT,_PASSIVE))
