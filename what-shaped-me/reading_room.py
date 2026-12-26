"""Offline companion essays. URLs are provenance only. No fetch, crawl or automatic read."""
from hashlib import sha256
from . import editions, prior_editions

ESSAYS = (
    ("way_greetings", "不懂语言的人，听得出停顿吗", "声音与交流",
     "NASA · Golden Record Greetings", "https://science.nasa.gov/mission/voyager/golden-record-contents/greetings/",
     "两艘旅行者号都带着金唱片。里面有用五十五种语言说出的问候。把这些话连起来想，最容易漏听的，也许是句子之间很短的空白。\n"
     "假如收件者没有词典，它或许会先发现，每隔一小段时间就换了一个声音。有人把一句话说得很长，有人很快就说完了。它能凭这个听出许多不同的说话者吗？\n"
     "也可以反过来想。若你收到一串完全听不懂的录音，你会把哪个瞬间当成第一句话的开头？"),
    ("way_wave", "把富士山画小", "绘画与远近",
     "大都会艺术博物馆 · 葛饰北斋《神奈川冲浪里》", "https://www.metmuseum.org/art/collection/search/45434",
     "《神奈川冲浪里》属于《富岳三十六景》。眼睛很容易被扑过来的浪头抓住。等看清浪的弯处，才发现那里还放着一座很小的富士山。\n"
     "把那座山暂时遮住，巨浪仍然是巨浪。把浪遮住，只留下远山，画面的时间好像忽然变慢了。\n"
     "有一种写法或许和这幅画相通。让一件很快就会过去的事占满前景，把真正长久的东西缩到角落。读者可以先看见其中任何一个。"),
    ("way_pine", "还活着的那一条树皮", "生物与时间",
     "美国国家公园管理局 · The Prometheus Story", "https://www.nps.gov/grba/learn/historyculture/the-prometheus-story.htm",
     "高海拔的刺果松有时看起来只剩光秃的骨架，沿着树干却还有一两条活着的树皮。它的根和上方的树体分区相连。一条根死去，树的其他部分仍可能活下去。\n"
     "远处的照片很难回答这棵树是否还活着。走到近前，再绕树一圈，先前藏在背面的一线生机才可能被看见。\n"
     "假设要为它画一张肖像，正面该从哪里算起？"),
    ("way_recipe", "信封背面的一顿早饭", "档案与日常生活",
     "美国国会图书馆 · Rosa Parks Papers", "https://blogs.loc.gov/manuscripts/2026/09/of-note-rosa-parkss-pancake-recipe/",
     "罗莎·帕克斯留下的文献里，有一份抄在信封背面的薄煎饼食谱。配料中有花生酱。\n"
     "想到一位历史人物时，很少有人先想到她的厨房。纸上的字又很容易让人往前多走一步，想象她某个清晨搅拌面糊的样子。可单凭这张纸，我们不知道她究竟做过多少次，也不知道她最喜欢什么口味。\n"
     "如果给这件藏品写两张说明牌，一张只写能确定的事，另一张允许虚构，两张会从哪个词开始分岔？"),
    ("way_pigeon", "最后一只和倒数第二只", "自然史与记录",
     "史密森学会 · The Last Passenger Pigeon", "https://www.si.edu/collections/snapshot/last-passenger-pigeon",
     "有名字、有日期，也有保存下来的标本。最后一只已知的旅鸽叫玛莎，1914 年 9 月 1 日死于辛辛那提动物园。\n"
     "倒数第二只呢？这份简短的馆藏介绍没有回答。再向前问，什么时候还有足够多的旅鸽，让一个人抬头看了几分钟，仍看不到群鸟的尾端？\n"
     "一个有确切日期的终点，能让人把目光停在那里。读完再往回走，也许才会发现自己想查的是一段漫长得多的变化。"),
    ("way_cliffs", "没有落脚处的悬崖", "天文与图像",
     "NASA · Cosmic Cliffs in the Carina Nebula", "https://science.nasa.gov/asset/webb/cosmic-cliffs-in-the-carina-nebula-nircam-and-miri-composite-image/",
     "韦布望远镜的两台相机合成了一幅恒星形成区的图像。它被叫作“宇宙悬崖”。一片起伏的气体和尘埃让人想起山脊，目光会不由自主地去找能站人的地方。\n"
     "把画面倒过来，山脊也许就成了悬在上方的云。图像里的天体没有挪动，观看者却可能失去熟悉的上下方向。\n"
     "若给这幅图再取一个名字，哪一处原先被山形掩盖的细节，会因为这个名字变得显眼？"),
)


def catalogue(local, *, include_builtin=False, language='zh'):
    """The operator's catalogue always wins, including on URL or edition collisions."""
    translated = {"en": editions.EN, "ja": editions.JA}.get(language)
    return _catalogue(local, include_builtin, translated)


def _catalogue(local, include_builtin, translated):
    if not local and not include_builtin:
        return ()
    cards = list(local)
    ids = {r["id"] for r in cards}
    urls = {r["url"].rstrip("/") for r in cards}
    editions = {r["edition_sha256"] for r in cards}
    for key,title,reason,credit,url,body in ESSAYS:
        if translated:
            title,reason,credit,body = translated[key]
        edition = sha256(body.encode("utf8")).hexdigest()
        if key in ids or url.rstrip("/") in urls or edition in editions:
            continue
        cards.append(dict(id=key,title=title,reason=reason,source=credit,url=url,
                          body=body,edition_sha256=edition,companion=True))
    return cards


def all_editions(local, *, include_builtin=False):
    """For exact citation lookup only. The public shelf shows a single edition per ID."""
    found = {}
    for texts in (None, editions.EN, editions.JA, prior_editions.EN, prior_editions.JA):
        for card in _catalogue(local, include_builtin, texts):
            found[card["id"],card["edition_sha256"]] = card
    return tuple(found.values())
