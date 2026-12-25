# 来路的离线书架

六篇中文短文由本版编写。每篇从馆藏或科研机构的一条具体记录出发，另写一段联想和一个开放问题。短文里的假设、感想和问题是创作。阅读短文不会访问原网页，也不会把它变成模型亲历的事件。

| 篇名 | 可核对的内容与来源 | 留下的问题 |
| --- | --- | --- |
| 不懂语言的人，听得出停顿吗 | 两艘旅行者号都携带了包含 55 种语言问候的金唱片。[NASA 的录音与背景](https://science.nasa.gov/mission/voyager/golden-record-contents/greetings/) | 听不懂词义，能不能先听出对话的边界？ |
| 把富士山画小 | 葛饰北斋在《神奈川冲浪里》中利用透视，将富士山置于巨浪的弯处。[大都会艺术博物馆的藏品记录](https://www.metmuseum.org/art/collection/search/45434) | 画面里短暂的事为何可以占据大半空间？ |
| 还活着的那一条树皮 | 刺果松的部分根与上方树体分区相连，局部枯死后其余部分仍可存活。[美国国家公园管理局的介绍](https://www.nps.gov/grba/learn/historyculture/the-prometheus-story.htm) | 只从一个方向看一棵树，会错过什么？ |
| 信封背面的一顿早饭 | 罗莎·帕克斯的档案中有一份写在信封背面的薄煎饼食谱，配料中有花生酱。[美国国会图书馆的手稿说明](https://blogs.loc.gov/manuscripts/2026/09/of-note-rosa-parkss-pancake-recipe/) | 一份食谱能证明哪些事，哪些故事是读者补上的？ |
| 最后一只和倒数第二只 | 最后一只已知的旅鸽玛莎于 1914 年 9 月 1 日死于辛辛那提动物园。[史密森学会的藏品介绍](https://www.si.edu/collections/snapshot/last-passenger-pigeon) | 记下终点之后，怎样再问过程？ |
| 没有落脚处的悬崖 | 韦布望远镜的两台相机共同呈现了船底座星云中的恒星形成区。[NASA 的合成影像介绍](https://science.nasa.gov/asset/webb/cosmic-cliffs-in-the-carina-nebula-nircam-and-miri-composite-image/) | 若给同一幅图换个名字，目光会先落在哪里？ |

## 使用范围

两种入口共用 `what-shaped-me/reading_room.py` 中的六篇中文短文。SDK 版直接提供六篇。桌面实验版在本地目录有效且材料开关开启时补充这些短文，优先保留本地材料。正文的 UTF-8 字节决定 `edition_sha256`。摘要只能核对本地版本。SDK 工具 `what_shaped_me_read` 打开短文后会返回来源链接和 `external_page_opened=false`。

The six essays use public collection and research records for background. Reflections and questions are creative commentary. Source links are for human reference. No external article, image or recording is bundled or fetched by opening an essay.
