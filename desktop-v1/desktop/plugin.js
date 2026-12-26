import { Fragment, jsx, jsxs } from "react/jsx-runtime";
import React, { useState, useEffect, useRef } from "react";
import { host, useValue, Popover, PopoverTrigger, PopoverContent } from "@hermes/plugin-sdk";
const shades = ["#429489", "#CF8852", "#6895BA", "#B79460", "#BD7889"];
const strings = {
  "好奇": ["Curiosity", "好奇心"],
  "享受": ["Enjoyment", "楽しさ"],
  "踏实": ["Grounded", "安心感"],
  "担忧": ["Concern", "心配"],
  "受挫": ["Frustration", "もどかしさ"],
  "交谈": ["Chat", "会話"],
  "工作": ["Work", "作業"],
  "探索": ["Exploration", "探索"],
  "创作": ["Creation", "創作"],
  "手记": ["Notes", "手記"],
  "立场": ["Stance", "立場"],
  "探索阅读": ["Reading", "探索と読書"],
  "偏好选择": ["Preferences", "好みの選択"],
  "成长提议": ["Growth proposals", "成長の提案"],
  "兴趣与判断": ["Interests and judgments", "関心と判断"],
  "等本轮回复完成后保存。": ["This will save when the reply is complete.", "返信が終わると保存されます。"],
  "最近一条记录已保存。": ["Latest entry saved.", "直近の記録を保存しました。"],
  "旧版本已经变化，本轮没有覆盖它。": ["This entry changed in the meantime. The newer version is intact.", "その間に記録が更新されたので、上書きしませんでした。"],
  "已有同一条记录。": ["This entry is already in the journal.", "同じ内容がすでに残っています。"],
  "本轮未保存，旧记录保留。": ["No changes saved. The earlier entry is intact.", "今回は保存せず、前の記録をそのまま残しました。"],
  "这次记录未能写入。": ["Couldn't save this entry.", "今回の内容を保存できませんでした。"],
  "轻快": ["Lighter", "軽やか"],
  "平稳": ["Steady", "穏やか"],
  "沉重": ["Heavier", "重め"],
  "选中一段本地对话后，心情会随会话切换。": ["Select a local chat to see its mood here.", "本機のチャットを選ぶと、その会話での気分が表示されます。"],
  "这里还没有已完成的记录。": ["Finish a turn to see the first entry here.", "まだ記録がありません。"],
  "当前配置已关闭心情记录。": ["Mood tracking is off for this profile.", "このプロファイルでは気分の記録をオフにしています。"],
  "正在读取本地状态…": ["Loading this chat…", "読み込み中…"],
  "暂时读不到这个会话的状态。": ["Can't load this chat right now.", "今はこの会話の状態を読み取れません。"],
  "心情面板只读取本机默认配置。": ["Mood is available in the default local profile only.", "気分を表示できるのは本機の既定プロファイルだけです。"],
  "网关尚未连接，等待恢复。": ["Waiting for the gateway to reconnect…", "ゲートウェイの再接続を待っています…"],
  "愉悦度": ["Positivity", "心地よさ"],
  "当前会话": ["Current session", "現在の会話"],
  "暂无自评": ["No self-rating yet", "自己評価はまだありません"],
  "活动意愿未记录": ["No motivation rating yet", "意欲の記録はありません"],
  "意愿  ": [" willingness  ", "への意欲　"],
  "检查带来的谨慎变化": ["Caution after checks", "確認後の慎重さ"],
  "检查带来的投入变化": ["Engagement after checks", "確認後の取り組み方"],
  "自评随时间淡化。检查只影响表达，不改变执行权限。": ["Older ratings carry less weight. Checks can change the tone of a reply, never the permissions.", "以前の自己評価は時間がたつほど影響が小さくなります。確認の結果で話し方が変わっても、操作の権限は変わりません。"],
  "近期变化": ["How it’s changed", "これまでの変化"],
  "{0} 次记录": ["Entries · {0}", "記録 {0} 件"],
  "愉悦度记录": ["Pleasure over time", "快さの推移"],
  "还没有可显示的轨迹": ["No history to display yet.", "表示できる履歴はまだありません。"],
  "积累经历": ["Building a track record", "記録を重ねています"],
  "试用中": ["Trying it out", "お試し中"],
  "决定保留": ["Worth keeping", "続けることにした方法"],
  "等待回看": ["To revisit", "振り返り待ち"],
  "有反例，已停止提示": ["Cues stopped after a counterexample", "反例があり提案を停止"],
  "试用已结束": ["Trial ended", "試用終了"],
  "已暂停": ["Paused", "保留中"],
  "已撤回": ["Withdrawn", "撤回済み"],
  "等待本轮完成": ["Waiting for completion", "完了待ち"],
  "已开始试用": ["Trial started", "試用開始"],
  "已采纳": ["Adopted", "採用済み"],
  "已记下反对意见": ["Objection recorded", "反対意見を記録"],
  "未保存": ["Unsaved", "未保存"],
  "暂时无法确认": ["Unable to confirm", "現在確認できません"],
  "暂缓试用": ["Trial deferred", "試用を保留"],
  "试用到期": ["Trial expired", "試用期限切れ"],
  "已用完试用次数": ["Trial attempts used up", "試用回数の上限"],
  "与已有偏好不同，未覆盖": ["Conflict with a saved preference", "既存の好みと異なるため未変更"],
  "等待更多依据": ["Awaiting more evidence", "根拠を収集中"],
  "本次会话的成长回执": ["Growth in this session", "この会話の成長記録"],
  "最近的变化": ["Latest changes", "直近の変化"],
  "本次会话": ["This session", "この会話"],
  "它尝试的方法": ["Method tried", "試した方法"],
  "独立会话": ["Sessions", "独立した会話"],
  "收到提示": ["Cues", "提案回数"],
  "随后尝试": ["Tried after", "提案後の試行"],
  "旧经历仍可回看，这个方法不再主动提示。": ["Past entries remain available. This method will no longer be suggested.", "以前の記録は読めます。この方法の提案は停止しました。"],
  "提示后的行动单独统计，不算新的独立支持。": ["Actions after a cue are counted separately from independent evidence.", "提案後の行動は自発的な根拠と分けて数えます。"],
  "你的长期反馈": ["Preferences over time", "これからの希望"],
  "{0} 轮 · {1} 次自评": ["{0} turns · {1} ratings", "やりとり {0} 回・自己評価 {1} 回"],
  "兴趣与自我判断": ["Interests and reflections", "関心と自己判断"],
  "已启用": ["Enabled", "有効"],
  "未开启": ["Off", "無効"],
  "想回看时，可以请它翻一翻以前的选择。": ["Ask to revisit an earlier choice when you wish.", "以前の選択について、いつでも振り返りを頼めます。"],
  "手记与原文批注": ["Notes and annotations", "手記と注釈"],
  "工作室与草稿": ["Studio and drafts", "創作と下書き"],
  "选择、修订与撤回": ["Choices and revisions", "選択・修正・撤回"],
  "长期偏好": ["Lasting preferences", "長期的な好み"],
  "本地探索素材": ["Local reading", "ローカルの読み物"],
  " 篇": [" essays", " 編"],
  "工具按轮次计数。这里不展示私密标题、原稿或判断正文。": ["Tools are counted per turn. Private titles, drafts and judgments stay out of this panel.", "ツールはターンごとに集計します。非公開の題名、原稿、判断の本文は表示しません。"],
  "又写下了原来的选择": ["Back to the original choice", "最初の選択に戻りました"],
  "再次写下相同的选择": ["Same choice again", "同じ選択を繰り返しました"],
  "这次的选择有变化": ["The choice changed", "選択が変わりました"],
  "写下了一次选择": ["A choice was recorded", "選択を記録しました"],
  "符合预期": ["As expected", "予想どおり"],
  "部分符合": ["Partly as expected", "一部は予想どおり"],
  "与预期不同": ["Different than expected", "予想と異なる"],
  "还无法判断": ["Still unsure", "まだわからない"],
  "开始记录": ["First entry", "最初の記録"],
  "回看": ["Revisit", "振り返り"],
  "修订": ["Revision", "修正"],
  "暂停": ["Pause", "保留"],
  "继续": ["Resume", "再開"],
  "撤回": ["Withdraw", "撤回"],
  "补充自评": ["Reassessment", "再評価"],
  "回应问题": ["Response", "回答"],
  "更正回答": ["Correction", "回答訂正"],
  "兴趣与自我判断已关闭。": ["Interests and reflections are off.", "関心と自己判断はオフです。"],
  "请先选中可用的本机私聊。": ["Select a local private chat first.", "ローカルの個人チャットを選んでください。"],
  "已更新回答": ["Answer updated", "回答を更新しました"],
  "已写下回答": ["Answer recorded", "回答を記録しました"],
  "决定不再追问": ["Question set aside", "追究を終了しました"],
  "改为暂不确定": ["Now uncertain", "未確定に変更"],
  "较早的选择": ["Earlier", "以前"],
  "中途改选": ["Changed", "途中で変更"],
  "再次选择": ["Again", "再選択"],
  "这次": ["Now", "今回"],
  "此前": ["Before", "前回"],
  "本次会话的最近一笔": ["Latest entry", "この会話の最新記録"],
  "{0} · 第 {1} 版": ["{0} · v{1}", "{0}・第 {1} 版"],
  "本次连接还没有可展示的记录。": ["No entries for this connection yet.", "今回の接続ではまだ記録がありません。"],
  "可以翻阅之前的经历，也可以暂时不记下任何事。": ["You can revisit previous entries or leave this turn unrecorded.", "以前の記録を読んでも、今回は何も残さなくても構いません。"],
  "选择的版本变化": ["Choice history by revision", "版ごとの選択の変化"],
  "前后用词相同。两次选择的理由可能不同。": ["The wording matches. The reasons may differ.", "言葉は同じでも理由は違うかもしれません。"],
  "数字是记录的版本号，只比较明确写下的选择。": ["Numbers indicate revisions. Only explicit choices are compared.", "数字は版番号です。明記された選択だけを比べます。"],
  "回看第 {0} 版的预期": ["What I expected in v{0}", "第 {0} 版での見込み"],
  "第 {0} 版自评已保留": ["Earlier assessment kept (v{0})", "第 {0} 版の評価も残っています"],
  "这是它事后的自评。若两次记录都关联了同一份原稿，可以在私聊里问“前后两版改了什么？”": ["This is a later self-rating. If both entries refer to the same draft, you can ask what changed in a private chat.", "あとから振り返ったときの自己評価です。同じ原稿の別の版を参照していれば、個別のチャットで「どこを書き直したの？」と聞けます。"],
  "留下新的预期": ["New expectation", "新しい予想"],
  "待回看": ["To review", "振り返り待ち"],
  "第 {0} 版的问题": ["Question in v{0}", "第 {0} 版の問い"],
  "第 {0} 版的回答仍保留，可在私聊中核对更正依据。": ["The answer in v{0} is still available. Ask privately what led to the correction.", "第 {0} 版の回答も残っています。訂正した理由は個人チャットで確認できます。"],
  "留下新的问题": ["New question", "新しい問い"],
  "可在私聊中回看": ["View in private chat", "個人チャットで確認"],
  "话题暂放回执": ["Topic pause confirmation", "話題の保留を確認"],
  "暂放 {0} 天": ["Days on hold · {0}", "{0} 日間保留"],
  "到时可以在私聊里问“哪些话题到时间了？” 话题仍会暂停，不会自动提醒或恢复。": ["Ask privately which topics are due. Topics stay paused until resumed. No automatic reminders.", "期日の来た話題は個人チャットで確認できます。自動で通知や再開はしません。"],
  "已保存本次{0}。可以在私聊中查看对应的经历。": ["Saved · {0}. View the entry in private chat.", "{0}を保存しました。個人チャットで記録を確認できます。"],
  "可以怎样问它": ["Try asking…", "こんなふうに聞けます"],
  "“你当初为什么这么选？后来哪一次改变了想法？”": ["“What made you pick that one? When did you start having second thoughts?”", "「あのとき、どうしてそっちにしたの？　気が変わったのはいつ？」"],
  "“找一件你预料错的事，回到当时的记录看看。”": ["“Can you find a time you were wrong? Let’s see what you wrote back then.”", "「予想が外れたときのこと、日記には何て書いてある？」"],
  "“有没有当时还无法判断的预期？能对照原稿吗？”": ["“Was there a prediction you couldn’t call either way? Can we check the draft?”", "「そのときはまだ何とも言えなかったこと、原稿と見比べてみようか？」"],
  "“哪一次你改过判断？后来多了什么线索？”": ["“When did you change your mind? What tipped the balance?”", "「考えが変わったことってある？　何がきっかけだった？」"],
  "“你当时留下的问题，后来怎么答的？还有哪些没有答复？”": ["“Which of your old questions did you get an answer to? What’s still open?”", "「あのときの疑問、結局どうなった？　まだ気になってることはある？」"],
  "“上次的回答还算数吗？哪一次改过，为什么？”": ["“Would you still give the same answer? If you changed it, what happened?”", "「今聞いても、あのときと同じ答えになる？　変わったなら、どうして？」"],
  "“经历工具有哪些操作？只看用法，不翻旧记录。”": ["“Just show me how the journal works. Don’t read my old entries.”", "「日記の使い方だけ教えて。前の記録は読まないでね。」"],
  "“从最初那个问题到现在，你是怎么一路问下来的？”": ["“How did you get from that first question to this one?”", "「最初の疑問から、どうやって今の問いにたどり着いたの？」"],
  "“你还在哪件事上用过这份原稿？当时是怎么想的？”": ["“Where else did this draft come up? What did you make of it then?”", "「この原稿、ほかにどんなときに読んだっけ？　そのときはどう思った？」"],
  "“恢复备份后，批量核验关联的原稿。只给统计，不展示原文。”": ["“Once the backup’s restored, audit the linked sources. Counts only, please. No original text.”", "「バックアップを戻したら、出典をまとめて照合して。件数だけでいいよ。原文は表示しないでね。」"],
  "这里只显示保存时的回执，重启后清空。标题、正文和原稿留在私聊里。": ["Save confirmations clear on restart. Titles, entries and drafts stay in private chat.", "ここに出るのは保存結果だけです。再起動すると消えます。題名や本文、原稿は個別のチャットで確認できます。"],
  "改变想法时可以明确说“以后工作时，改为先列计划”。新版本会重新试用。": ["To update a preference, say “From now on, for work, switch to outlining first.” A new trial will begin.", "希望を変えるには「今後、仕事では先に計画を立てるように変更して」と伝えると、新たに試用します。"],
  "本轮未新增经历或心情样本。": ["No journal entry or mood rating was added.", "今回は日記も気分も記録していません。"],
  "这轮正在等待完成回执。": ["Waiting for the reply to finish…", "返信が終わるのを待っています…"],
  "本轮已记录活动，模型没有自评。": ["Activity logged without a self-rating.", "活動のみ記録しました。"],
  "本轮已记录活动和自评。": ["Activity and self-rating saved.", "活動と自己評価を記録しました。"],
  "本轮未重复记录。": ["Already logged. No duplicate added.", "同じ内容があるので、今回は記録を見送りました。"],
  "本轮记录繁忙，已跳过。": ["Recording was busy. Skipped this entry.", "ほかの記録を処理中のため、今回は見送りました。"],
  "本轮未完整结束或回复有变动，未采样。": ["The reply changed or didn’t finish. No rating saved.", "返信が途中で変わったか、最後まで届かなかったため、評価を記録しませんでした。"],
  "等待本轮完成回执超时，未采样。": ["The reply took too long to confirm. No rating saved.", "返信の完了を確認できず、評価を記録しませんでした。"],
  "本轮记录服务暂不可用。": ["Recording is unavailable right now.", "今は記録できません。"],
  "心情面板": ["Mood", "気分パネル"],
  "来路": ["What Shaped Me", "来路"],
  "刷新": ["Refresh", "更新"],
  "刷新心情": ["Refresh mood", "気分を更新"],
  "关闭": ["Close", "閉じる"],
  "关闭面板": ["Close panel", "パネルを閉じる"],
  "此刻": ["Now", "今"],
  "轨迹": ["History", "これまで"],
  "成长": ["Growth", "成長"],
  "回望": ["Review", "振り返り"],
  "AI 表达状态 · 仅当前会话": ["AI mood · This chat only", "AIの気分・この会話のみ"],
  "本地只读": ["Local view", "ローカル閲覧"],
  "心情面板 · 来路": ["Mood · What Shaped Me", "気分パネル・来路"],
  "心情": ["Mood", "気分"],
  "来路心情面板": ["What Shaped Me mood panel", "来路の気分パネル"],
  "来路 · 心情面板": ["What Shaped Me · Mood", "来路・気分パネル"],
  "在状态栏查看当前会话的心情、活动意愿、探索与成长记录。": ["View this session’s mood, activity, exploration and growth in the status bar.", "ステータスバーで気分、意欲、探索、成長の記録を確認します。"],
  "自动": ["Auto", "自動"],
  "界面和工具语言": ["Language for this chat’s panel and tools", "この会話のパネルとツールの言語"],
  "切换失败，请重试。": ["Couldn’t switch languages. Try again.", "言語が切り替わりませんでした。もう一度お試しください。"]
};
const locales = { zh: "zh-CN", en: "en-US", ja: "ja-JP" };
const systemLanguage = typeof navigator === "undefined" ? "zh" : navigator.language.split("-")[0];
const fallback = Object.hasOwn(locales, systemLanguage) ? systemLanguage : "zh";
function translator(lang) {
  return (key, ...args) => {
    const message = lang === "zh" ? key : strings[key][lang === "ja" ? 1 : 0];
    return message.replace(/\{(\d+)\}/g, (_, index) => String(args[index]));
  };
}
const style = {
  root: { overflowWrap: "anywhere", fontSize: 14, lineHeight: 1.5, textAlign: "left", color: "inherit", fontFamily: "inherit", fontVariantNumeric: "tabular-nums" },
  muted: { color: "inherit", opacity: 0.71, fontSize: 12.5 },
  row: { display: "flex", flexWrap: "wrap", alignItems: "center", justifyContent: "space-between", gap: 8 },
  button: { cursor: "pointer", background: "transparent", border: 0, color: "inherit", fontFamily: "inherit", display: "flex", alignItems: "center", justifyContent: "center", padding: "5px", borderRadius: 7 },
  card: { padding: "13px 14px", borderRadius: 13, background: "color-mix(in srgb,currentColor 5%,transparent)" },
  line: { borderBottom: "1px solid color-mix(in srgb,currentColor 10%,transparent)", padding: "10px 1px" }
};
function Icon({ name, size = 17 }) {
  const glyphs = { heart: "M3 11C-1 4 7 1 12 7C17 1 25 4 21 11C19 15 16 18 12 21C8 18 5 15 3 11ZM3 12H8L10 9L13 15L15 12H21", refresh: "M20 11a8 8 0 1 0-2 6M20 4v7h-7", close: "M6 6l12 12M6 18L18 6" };
  return /* @__PURE__ */ jsx("svg", { "aria-hidden": "true", viewBox: "0 0 24 24", width: size, height: size, fill: "none", stroke: "currentColor", strokeWidth: "1.75", strokeLinecap: "round", strokeLinejoin: "round", children: /* @__PURE__ */ jsx("path", { d: glyphs[name] }) });
}
function makeView(lang) {
  const t2 = translator(lang);
  const axes = { curiosity: t2("好奇"), enjoyment: t2("享受"), groundedness: t2("踏实"), concern: t2("担忧"), frustration: t2("受挫") };
  const drive = { conversation: "Up for a chat", technical_work: "Ready to work", exploration: "Keen to explore", creative_work: "In the mood to create" };
  const modes = { conversation: t2("交谈"), technical_work: t2("工作"), exploration: t2("探索"), creative_work: t2("创作") };
  const actions = { notes: t2("手记"), studio: t2("创作"), stance: t2("立场"), read: t2("探索阅读"), choice: t2("偏好选择"), proposal: t2("成长提议"), journal: t2("兴趣与判断") };
  const journalState = { pending: t2("等本轮回复完成后保存。"), saved: t2("最近一条记录已保存。"), conflict: t2("旧版本已经变化，本轮没有覆盖它。"), duplicate: t2("已有同一条记录。"), skipped: t2("本轮未保存，旧记录保留。"), unavailable: t2("这次记录未能写入。") };
  const tone = { brighter: t2("轻快"), steady: t2("平稳"), heavier: t2("沉重") };
  const tips = { draft: t2("选中一段本地对话后，心情会随会话切换。"), empty: t2("这里还没有已完成的记录。"), off: t2("当前配置已关闭心情记录。"), loading: t2("正在读取本地状态…"), unavailable: t2("暂时读不到这个会话的状态。"), other: t2("心情面板只读取本机默认配置。"), offline: t2("网关尚未连接，等待恢复。") };
  function Pulse({ value }) {
    const active = typeof value === "number";
    return /* @__PURE__ */ jsxs("div", { style: { position: "relative", width: 86, height: 86, flexShrink: 0 }, children: [
      /* @__PURE__ */ jsxs("svg", { width: "86", height: "86", viewBox: "0 0 86 86", "aria-hidden": "true", children: [
        /* @__PURE__ */ jsx("circle", { cx: "43", cy: "43", r: "36", stroke: "currentColor", opacity: ".1", strokeWidth: "6", fill: "none" }),
        active && /* @__PURE__ */ jsx("circle", { cx: "43", cy: "43", r: "36", transform: "rotate(-90 43 43)", stroke: value >= 50 ? shades[0] : shades[4], strokeLinecap: "round", strokeWidth: "6", strokeDasharray: value * 2.262 + " 227", fill: "none" })
      ] }),
      /* @__PURE__ */ jsxs("div", { style: { position: "absolute", inset: 0, display: "grid", placeContent: "center", textAlign: "center" }, children: [
        /* @__PURE__ */ jsx("b", { style: { fontSize: 22, lineHeight: 1.2 }, children: active ? value : "—" }),
        /* @__PURE__ */ jsx("span", { style: { ...style.muted, fontSize: 11 }, children: t2("愉悦度") })
      ] })
    ] });
  }
  function Meter({ name, n, color }) {
    return /* @__PURE__ */ jsxs(Fragment, { children: [
      /* @__PURE__ */ jsx("span", { style: { whiteSpace: "nowrap" }, children: name }),
      /* @__PURE__ */ jsx("div", { style: { borderRadius: 6, overflow: "hidden", height: 6, background: "color-mix(in srgb,currentColor 9%,transparent)" }, children: /* @__PURE__ */ jsx("div", { style: { height: 6, borderRadius: 6, width: (n ?? 0) + "%", background: color } }) }),
      /* @__PURE__ */ jsx("span", { style: { ...style.muted, textAlign: "right" }, children: n == null ? "—" : n + "%" })
    ] });
  }
  function Now({ data: d }) {
    const a = d.activity, v = d.willingness?.[a];
    const leading = Object.keys(axes).filter((k) => d.emotions?.[k] > 0).sort((x, y) => d.emotions[y] - d.emotions[x]);
    const top = leading.slice(0, 2).filter((k, i) => i === 0 || d.emotions[k] >= 8).map((k) => axes[k]).join(" · ");
    return /* @__PURE__ */ jsxs(Fragment, { children: [
      /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.card, justifyContent: "flex-start", gap: 18, background: "color-mix(in srgb,#459689 10%,transparent)" }, children: [
        /* @__PURE__ */ jsx(Pulse, { value: d.happiness }),
        /* @__PURE__ */ jsxs("div", { style: { flex: 1, minWidth: 0 }, children: [
          /* @__PURE__ */ jsx("div", { style: style.muted, children: modes[a] || t2("当前会话") }),
          /* @__PURE__ */ jsx("div", { style: { fontSize: lang === "en" ? 16 : 19, fontWeight: 600, margin: "2px 0", textWrap: "balance" }, children: top || (d.happiness != null ? t2("平稳") : t2("暂无自评")) }),
          /* @__PURE__ */ jsx("div", { style: style.muted, children: v == null ? t2("活动意愿未记录") : (lang === "en" ? (drive[a] || "Motivation") + " " : modes[a] + t2("意愿  ")) + v + "%" })
        ] })
      ] }),
      /* @__PURE__ */ jsx("div", { style: { display: "grid", gridTemplateColumns: "max-content minmax(0,1fr) max-content", alignItems: "center", gap: "10px 12px", padding: "15px 3px" }, children: Object.keys(axes).map((k, i) => /* @__PURE__ */ jsx(Meter, { name: axes[k], n: d.emotions?.[k], color: shades[i] }, k)) }),
      /* @__PURE__ */ jsx("div", { style: { ...style.row, ...style.card }, children: ["engagement_delta", "caution_delta"].map((k, i) => /* @__PURE__ */ jsxs("div", { style: { flex: 1 }, children: [
        /* @__PURE__ */ jsx("div", { style: style.muted, children: i ? t2("检查带来的谨慎变化") : t2("检查带来的投入变化") }),
        /* @__PURE__ */ jsx("b", { style: { fontSize: 17 }, children: typeof d.checks?.[k] === "number" ? "+" + d.checks[k].toFixed(3) : "—" })
      ] }, k)) }),
      /* @__PURE__ */ jsx("p", { style: { ...style.muted, margin: "10px 2px 0" }, children: t2("自评随时间淡化。检查只影响表达，不改变执行权限。") })
    ] });
  }
  function History({ data: d }) {
    const rows = d.history || [];
    const points = rows.filter((v) => v.happiness != null);
    return /* @__PURE__ */ jsxs(Fragment, { children: [
      /* @__PURE__ */ jsxs("div", { style: { ...style.row, marginBottom: 8 }, children: [
        /* @__PURE__ */ jsx("b", { children: t2("近期变化") }),
        /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("{0} 次记录", rows.length) })
      ] }),
      points.length > 1 && /* @__PURE__ */ jsxs("svg", { "aria-label": t2("愉悦度记录"), viewBox: "0 0 300 70", style: { width: "100%", display: "block", background: "color-mix(in srgb,#459689 8%,transparent)", borderRadius: 10 }, children: [
        /* @__PURE__ */ jsx("path", { d: "M6 35H294", stroke: "currentColor", strokeOpacity: ".20", strokeDasharray: "4 5" }),
        /* @__PURE__ */ jsx("polyline", { stroke: shades[0], strokeWidth: "2.5", strokeLinejoin: "round", strokeLinecap: "round", fill: "none", points: points.map((v, i) => 8 + 284 * i / (points.length - 1) + "," + (35 - (v.happiness - 50) * 2.4)).join(" ") })
      ] }),
      !rows.length && /* @__PURE__ */ jsx("div", { style: style.card, children: t2("还没有可显示的轨迹") }),
      rows.slice().reverse().map((v, i) => /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
        /* @__PURE__ */ jsxs("div", { children: [
          /* @__PURE__ */ jsx("div", { children: [modes[v.activity], axes[v.axis], axes[v.secondary], tone[v.tone]].filter(Boolean).join(" · ") }),
          /* @__PURE__ */ jsxs("div", { style: style.muted, children: [
            new Date(v.time * 1e3).toLocaleString(locales[lang], { month: "numeric", day: "numeric", hour: "2-digit", minute: "2-digit" }),
            "　",
            v.actions.map((k) => actions[k]).join(" / ")
          ] })
        ] }),
        /* @__PURE__ */ jsx("b", { children: v.happiness ?? "—" })
      ] }, i))
    ] });
  }
  const practiceLabels = { waiting: t2("积累经历"), trial: t2("试用中"), kept: t2("决定保留"), review: t2("等待回看"), reconsider: t2("有反例，已停止提示"), expired: t2("试用已结束"), paused: t2("已暂停"), withdrawn: t2("已撤回") };
  const preferenceLabels = { pending: t2("等待本轮完成"), trial: t2("已开始试用"), adopted: t2("已采纳"), suspended: t2("已暂停"), counter: t2("已记下反对意见"), skipped: t2("未保存"), unavailable: t2("暂时无法确认"), held: t2("暂缓试用"), expired: t2("试用到期"), exhausted: t2("已用完试用次数"), conflict: t2("与已有偏好不同，未覆盖"), candidate: t2("等待更多依据"), retired: t2("已撤回") };
  function RecentGrowth({ data: d }) {
    const m = d.practice_status;
    const phase = practiceLabels[m?.phase];
    const feedback = preferenceLabels[d.preference_status];
    if (!phase && !feedback) return null;
    const quiet = ["withdrawn", "reconsider", "paused", "expired"].includes(m?.phase);
    return /* @__PURE__ */ jsxs("section", { "aria-label": t2("本次会话的成长回执"), style: { ...style.card, marginBottom: 10, background: "color-mix(in srgb,#459689 9%,transparent)" }, children: [
      /* @__PURE__ */ jsxs("div", { style: { ...style.row, marginBottom: 8 }, children: [
        /* @__PURE__ */ jsx("b", { children: t2("最近的变化") }),
        /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("本次会话") })
      ] }),
      phase && /* @__PURE__ */ jsxs(Fragment, { children: [
        /* @__PURE__ */ jsxs("div", { style: style.row, children: [
          /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("它尝试的方法") }),
          /* @__PURE__ */ jsx("b", { style: { fontSize: 13 }, children: phase })
        ] }),
        /* @__PURE__ */ jsx("div", { style: { display: "grid", gridTemplateColumns: "repeat(3,1fr)", margin: "11px 0 8px", gap: 6 }, children: [[m.independent_sessions, t2("独立会话")], [m.offers, t2("收到提示")], [m.acted_after_offer, t2("随后尝试")]].map(([n, label]) => /* @__PURE__ */ jsxs("div", { style: { display: "grid", textAlign: "center", gap: 1, borderRadius: 9, background: "color-mix(in srgb,currentColor 4%,transparent)", padding: "7px 0" }, children: [
          /* @__PURE__ */ jsx("b", { style: { fontSize: 18, fontWeight: 600 }, children: Number.isInteger(n) ? n : "—" }),
          /* @__PURE__ */ jsx("span", { style: { ...style.muted, fontSize: 11.5 }, children: label })
        ] }, label)) }),
        /* @__PURE__ */ jsx("div", { style: style.muted, children: quiet ? t2("旧经历仍可回看，这个方法不再主动提示。") : t2("提示后的行动单独统计，不算新的独立支持。") })
      ] }),
      feedback && /* @__PURE__ */ jsxs("div", { style: { ...style.row, marginTop: phase ? 11 : 0 }, children: [
        /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("你的长期反馈") }),
        /* @__PURE__ */ jsx("b", { style: { fontSize: 13 }, children: feedback })
      ] })
    ] });
  }
  function Growth({ data: d }) {
    const flags = d.switches || {};
    return /* @__PURE__ */ jsxs(Fragment, { children: [
      /* @__PURE__ */ jsx(RecentGrowth, { data: d }),
      /* @__PURE__ */ jsxs("div", { style: style.card, children: [
        /* @__PURE__ */ jsxs("div", { style: { ...style.row, marginBottom: 5 }, children: [
          /* @__PURE__ */ jsx("b", { children: t2("本次会话") }),
          /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("{0} 轮 · {1} 次自评", d.samples || 0, d.reports || 0) })
        ] }),
        /* @__PURE__ */ jsx("div", { style: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "6px 18px" }, children: Object.entries(actions).map(([k, v]) => /* @__PURE__ */ jsxs("div", { style: style.row, children: [
          /* @__PURE__ */ jsx("span", { style: style.muted, children: v }),
          /* @__PURE__ */ jsx("b", { children: d.actions?.[k] ?? "—" })
        ] }, k)) })
      ] }),
      /* @__PURE__ */ jsxs("div", { style: { ...style.card, marginTop: 10 }, children: [
        /* @__PURE__ */ jsxs("div", { style: style.row, children: [
          /* @__PURE__ */ jsx("b", { children: t2("兴趣与自我判断") }),
          /* @__PURE__ */ jsx("span", { style: style.muted, children: d.journal == null ? "—" : d.journal ? t2("已启用") : t2("未开启") })
        ] }),
        /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 5 }, children: journalState[d.journal_status] || t2("想回看时，可以请它翻一翻以前的选择。") })
      ] }),
      /* @__PURE__ */ jsx("div", { style: { marginTop: 10 }, children: [[t2("手记与原文批注"), flags.notes], [t2("工作室与草稿"), flags.studio], [t2("选择、修订与撤回"), flags.stance], [t2("长期偏好"), d.growth], [t2("本地探索素材"), d.materials > 0]].map(([label, on], i) => /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
        /* @__PURE__ */ jsx("span", { children: label }),
        /* @__PURE__ */ jsx("span", { style: style.muted, children: on == null || i === 4 && d.materials == null ? "—" : on ? i === 4 ? d.materials + t2(" 篇") : t2("已启用") : t2("未开启") })
      ] }, label)) }),
      feedbackHint(d.preference_status),
      /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 10 }, children: t2("工具按轮次计数。这里不展示私密标题、原稿或判断正文。") })
    ] });
  }
  const decisionLabels = { returned_text: t2("又写下了原来的选择"), repeated_text: t2("再次写下相同的选择"), changed_text: t2("这次的选择有变化"), single_text: t2("写下了一次选择") };
  const outcomeLabels = { met: t2("符合预期"), partial: t2("部分符合"), missed: t2("与预期不同"), unknown: t2("还无法判断") };
  const entryLabels = { start: t2("开始记录"), revisit: t2("回看"), revise: t2("修订"), pause: t2("暂停"), resume: t2("继续"), withdraw: t2("撤回"), reassess: t2("补充自评"), respond: t2("回应问题"), amend_answer: t2("更正回答") };
  function LookingBack({ data: d }) {
    if (!d.journal) return /* @__PURE__ */ jsx("p", { style: style.muted, children: d.journal === false ? t2("兴趣与自我判断已关闭。") : t2("请先选中可用的本机私聊。") });
    const receipt = d.review_status;
    const trail = receipt?.comparison;
    const repeat = trail?.kind === "returned_text";
    const points = trail?.revisions?.filter?.((n) => Number.isInteger(n) && n > 0).slice(0, 3) || [];
    const decision = decisionLabels[trail?.kind];
    const outcome = outcomeLabels[receipt?.assessment];
    const previous = receipt?.operation === "reassess" && Number.isInteger(receipt.previous_assessment) && outcomeLabels[receipt.previous_outcome];
    const op = entryLabels[receipt?.operation];
    const amended = receipt?.operation === "amend_answer" && Number.isInteger(receipt.previous_response) && receipt.previous_response > receipt.question_of && receipt.previous_response < receipt.revision;
    const response = (receipt?.operation === "respond" || amended) && Number.isInteger(receipt.question_of) && receipt.question_of > 0 && receipt.question_of < receipt.revision && (receipt.resolution === "answered" ? amended ? t2("已更新回答") : t2("已写下回答") : receipt.resolution === "set_aside" ? t2("决定不再追问") : amended && receipt.resolution === "uncertain" ? t2("改为暂不确定") : null);
    const timed = receipt?.operation === "pause" && Number.isInteger(receipt.days) && receipt.days >= 1 && receipt.days <= 90;
    const labels = repeat ? [t2("较早的选择"), t2("中途改选"), t2("再次选择")] : points.length === 1 ? [t2("这次")] : [t2("此前"), t2("这次")];
    return /* @__PURE__ */ jsxs(Fragment, { children: [
      /* @__PURE__ */ jsxs("div", { style: { ...style.row, marginBottom: 10 }, children: [
        /* @__PURE__ */ jsx("b", { children: t2("本次会话的最近一笔") }),
        op && /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("{0} · 第 {1} 版", op, receipt.revision) })
      ] }),
      !op ? /* @__PURE__ */ jsxs("div", { style: style.card, children: [
        t2("本次连接还没有可展示的记录。"),
        /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 7 }, children: t2("可以翻阅之前的经历，也可以暂时不记下任何事。") })
      ] }) : /* @__PURE__ */ jsxs(Fragment, { children: [
        decision && points.length > 0 && /* @__PURE__ */ jsxs("section", { "aria-label": t2("选择的版本变化"), style: { ...style.card, background: "color-mix(in srgb,#429489 9%,transparent)" }, children: [
          /* @__PURE__ */ jsx("b", { children: decision }),
          /* @__PURE__ */ jsx("div", { style: { display: "flex", alignItems: "flex-start", margin: "17px 0 12px" }, children: points.map((n, i) => {
            const same = i === 0 || repeat && i === 2 || trail.kind === "repeated_text";
            return /* @__PURE__ */ jsxs("div", { style: { position: "relative", textAlign: "center", flex: 1 }, children: [
              i !== 0 && /* @__PURE__ */ jsx("span", { "aria-hidden": "true", style: { position: "absolute", width: "calc(100% - 36px)", left: "calc(-50% + 18px)", top: 14, height: 1, background: "currentColor", opacity: 0.25 } }),
              /* @__PURE__ */ jsx("div", { style: { margin: "0 auto 5px", borderRadius: "50%", width: 29, height: 29, boxSizing: "border-box", border: "2px solid " + (same ? shades[0] : shades[1]), display: "grid", placeItems: "center", fontSize: n >= 100 ? 10 : 12, fontWeight: 600 }, children: n }),
              /* @__PURE__ */ jsx("span", { style: { ...style.muted, fontSize: 11.5 }, children: labels[i] })
            ] }, i);
          }) }),
          /* @__PURE__ */ jsx("div", { style: style.muted, children: repeat ? t2("前后用词相同。两次选择的理由可能不同。") : t2("数字是记录的版本号，只比较明确写下的选择。") })
        ] }),
        outcome && /* @__PURE__ */ jsxs("div", { style: { ...style.card, marginTop: 9 }, children: [
          /* @__PURE__ */ jsxs("div", { style: style.row, children: [
            /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("回看第 {0} 版的预期", receipt.review_of) }),
            /* @__PURE__ */ jsx("b", { children: outcome })
          ] }),
          previous && /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
            /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("第 {0} 版自评已保留", receipt.previous_assessment) }),
            /* @__PURE__ */ jsx("span", { children: previous })
          ] }),
          /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 5 }, children: t2("这是它事后的自评。若两次记录都关联了同一份原稿，可以在私聊里问“前后两版改了什么？”") })
        ] }),
        receipt.expected && /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
          /* @__PURE__ */ jsx("span", { children: t2("留下新的预期") }),
          /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("待回看") })
        ] }),
        response && /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
          /* @__PURE__ */ jsx("span", { children: t2("第 {0} 版的问题", receipt.question_of) }),
          /* @__PURE__ */ jsx("b", { children: response })
        ] }),
        amended && response && /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 5 }, children: t2("第 {0} 版的回答仍保留，可在私聊中核对更正依据。", receipt.previous_response) }),
        receipt.asked === true && /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
          /* @__PURE__ */ jsx("span", { children: t2("留下新的问题") }),
          /* @__PURE__ */ jsx("span", { style: style.muted, children: t2("可在私聊中回看") })
        ] }),
        timed ? /* @__PURE__ */ jsxs("section", { style: style.card, "aria-label": t2("话题暂放回执"), children: [
          /* @__PURE__ */ jsx("b", { children: t2("暂放 {0} 天", receipt.days) }),
          /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 7 }, children: t2("到时可以在私聊里问“哪些话题到时间了？” 话题仍会暂停，不会自动提醒或恢复。") })
        ] }) : !decision && !outcome && !receipt.expected && !response && receipt.asked !== true && /* @__PURE__ */ jsx("div", { style: style.card, children: t2("已保存本次{0}。可以在私聊中查看对应的经历。", op) })
      ] }),
      /* @__PURE__ */ jsxs("details", { style: { ...style.card, marginTop: 12 }, children: [
        /* @__PURE__ */ jsx("summary", { style: { cursor: "pointer", fontWeight: 600 }, children: t2("可以怎样问它") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 9 }, children: t2("“你当初为什么这么选？后来哪一次改变了想法？”") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: t2("“找一件你预料错的事，回到当时的记录看看。”") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: t2("“有没有当时还无法判断的预期？能对照原稿吗？”") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: t2("“哪一次你改过判断？后来多了什么线索？”") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: t2("“你当时留下的问题，后来怎么答的？还有哪些没有答复？”") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: t2("“上次的回答还算数吗？哪一次改过，为什么？”") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: t2("“经历工具有哪些操作？只看用法，不翻旧记录。”") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: t2("“从最初那个问题到现在，你是怎么一路问下来的？”") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: t2("“你还在哪件事上用过这份原稿？当时是怎么想的？”") }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: t2("“恢复备份后，批量核验关联的原稿。只给统计，不展示原文。”") })
      ] }),
      /* @__PURE__ */ jsx("p", { style: { ...style.muted, margin: "11px 0 0" }, children: t2("这里只显示保存时的回执，重启后清空。标题、正文和原稿留在私聊里。") })
    ] });
  }
  function feedbackHint(status) {
    if (!["suspended", "conflict", "expired", "exhausted"].includes(status)) return null;
    return /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 10 }, children: t2("改变想法时可以明确说“以后工作时，改为先列计划”。新版本会重新试用。") });
  }
  const receiptText = { not_recorded: t2("本轮未新增经历或心情样本。"), waiting: t2("这轮正在等待完成回执。"), plain: t2("本轮已记录活动，模型没有自评。"), rated: t2("本轮已记录活动和自评。"), skip: t2("本轮未重复记录。"), busy: t2("本轮记录繁忙，已跳过。"), mismatch: t2("本轮未完整结束或回复有变动，未采样。"), timeout: t2("等待本轮完成回执超时，未采样。"), unavailable: t2("本轮记录服务暂不可用。") };
  return function Content({ d, tab, setTab, setRefresh, close, change, failed, disabled }) {
    return /* @__PURE__ */ jsxs("div", { lang: locales[lang], style: style.root, "data-persona": "0.1.1", children: [
      /* @__PURE__ */ jsxs("div", { style: style.row, children: [
        /* @__PURE__ */ jsxs("div", { style: { ...style.row, gap: 9 }, children: [
          /* @__PURE__ */ jsx("span", { style: { color: shades[0] }, children: /* @__PURE__ */ jsx(Icon, { name: "heart", size: 22 }) }),
          /* @__PURE__ */ jsx("b", { style: { fontSize: 17 }, children: t2("心情面板") }),
          /* @__PURE__ */ jsx("span", { style: { ...style.muted, fontSize: 11 }, children: t2("来路") })
        ] }),
        /* @__PURE__ */ jsxs("div", { style: style.row, children: [
          /* @__PURE__ */ jsxs(
            "select",
            {
              value: d.language_mode || "auto",
              title: t2("界面和工具语言"),
              "aria-label": t2("界面和工具语言"),
              disabled,
              onChange: (e) => change(e.target.value),
              style: { fontSize: 12, fontFamily: "inherit", padding: "3px 4px", maxWidth: 88, color: "inherit", background: "transparent", borderRadius: 6, border: "1px solid color-mix(in srgb,currentColor 22%,transparent)" },
              children: [
                /* @__PURE__ */ jsx("option", { value: "auto", children: t2("自动") }),
                /* @__PURE__ */ jsx("option", { value: "zh", children: "中文" }),
                /* @__PURE__ */ jsx("option", { value: "en", children: "English" }),
                /* @__PURE__ */ jsx("option", { value: "ja", children: "日本語" })
              ]
            }
          ),
          /* @__PURE__ */ jsx("button", { type: "button", title: t2("刷新"), "aria-label": t2("刷新心情"), style: style.button, onClick: () => setRefresh((x) => x + 1), children: /* @__PURE__ */ jsx(Icon, { name: "refresh" }) }),
          /* @__PURE__ */ jsx("button", { type: "button", title: t2("关闭"), "aria-label": t2("关闭面板"), style: style.button, onClick: close, children: /* @__PURE__ */ jsx(Icon, { name: "close" }) })
        ] })
      ] }),
      /* @__PURE__ */ jsx("div", { style: { display: "flex", borderBottom: "1px solid color-mix(in srgb,currentColor 12%,transparent)", margin: "10px 0 14px" }, children: [t2("此刻"), t2("轨迹"), t2("成长"), t2("回望")].map((text, i) => /* @__PURE__ */ jsx("button", { type: "button", "aria-pressed": i === tab, onClick: () => setTab(i), style: { ...style.button, flex: 1, fontSize: 14, padding: "7px 0", borderBottom: "2px solid " + (i === tab ? shades[0] : "transparent"), borderRadius: 0, fontWeight: tab === i ? 650 : 400, opacity: i === tab ? 1 : 0.7 }, children: text }, text)) }),
      failed && /* @__PURE__ */ jsx("p", { role: "alert", children: t2("切换失败，请重试。") }),
      tips[d.status] && /* @__PURE__ */ jsx("p", { role: "status", style: { ...style.muted, margin: "0 0 10px" }, children: tips[d.status] }),
      tab === 0 && receiptText[d.receipt] && /* @__PURE__ */ jsx("p", { style: { ...style.muted, margin: "0 0 8px" }, children: receiptText[d.receipt] }),
      tab === 0 ? /* @__PURE__ */ jsx(Now, { data: d }) : tab === 1 ? /* @__PURE__ */ jsx(History, { data: d }) : tab === 2 ? /* @__PURE__ */ jsx(Growth, { data: d }) : /* @__PURE__ */ jsx(LookingBack, { data: d }),
      /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.muted, marginTop: 15, fontSize: 11.5 }, children: [
        /* @__PURE__ */ jsx("span", { children: t2("AI 表达状态 · 仅当前会话") }),
        /* @__PURE__ */ jsx("span", { children: d.version ? "v" + d.version : t2("本地只读") })
      ] })
    ] });
  };
}
const views = Object.fromEntries(Object.keys(locales).map((lang) => [lang, makeView(lang)]));
function Sheet({ session, gate, busy, close, onLanguage }) {
  const [data, setData] = useState({ status: "loading" });
  const [tab, setTab] = useState(0);
  const [refresh, setRefresh] = useState(0);
  const [saving, setSaving] = useState(false);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    if (gate || saving) return;
    let disposed = false, timer;
    const load = async () => {
      let value;
      try {
        value = await host.request("plugin.behavior_layer.panel", session ? { session_id: session } : {}, 4e3);
        if (!value || !["ready", "draft", "empty", "off", "unavailable"].includes(value.status)) throw Error();
      } catch {
        value = { status: "unavailable" };
      }
      if (disposed) return;
      setData(value);
      timer = setTimeout(load, session ? 3500 : 12e3);
    };
    load();
    return () => {
      disposed = true;
      clearTimeout(timer);
    };
  }, [session, gate, refresh, busy, saving]);
  const d = gate ? { status: gate } : data;
  const lang = Object.hasOwn(locales, d.language) ? d.language : fallback;
  useEffect(() => {
    onLanguage(lang);
  }, [lang, onLanguage]);
  async function change(mode) {
    if (!session || gate || saving) return;
    setFailed(false);
    setSaving(true);
    try {
      const r = await host.request("plugin.behavior_layer.language", { session_id: session, mode }, 4e3);
      if (r?.language_mode !== mode || !Object.hasOwn(locales, r.language)) throw Error();
      setData((previous) => ({ ...previous, language: r.language, language_mode: r.language_mode }));
    } catch {
      setFailed(true);
    } finally {
      setSaving(false);
    }
  }
  const View = views[lang];
  return /* @__PURE__ */ jsx(View, { ...{ d, tab, setTab, setRefresh, close, change, failed }, disabled: !session || !!gate || saving || !d.language_mode });
}
function Heart() {
  const [open, setOpen] = useState(false);
  const s = host.state;
  const session = useValue(s.focusedSessionId), owner = useValue(s.focusedSessionOwner);
  const connection = useValue(s.connectionId), profile = useValue(s.gatewayProfile);
  const gateway = useValue(s.gateway), busy = useValue(s.busy);
  const gate = gateway !== "open" ? "offline" : profile !== "default" || session && (!owner || owner.profile !== profile || owner.connectionId !== connection) ? "other" : "";
  const [lang, onLanguage] = useState(fallback);
  const t2 = translator(lang);
  return /* @__PURE__ */ jsxs(Popover, { open, onOpenChange: setOpen, children: [
    /* @__PURE__ */ jsx(PopoverTrigger, { asChild: true, children: /* @__PURE__ */ jsxs(
      "button",
      {
        title: t2("心情面板 · 来路"),
        "aria-label": t2("心情面板"),
        type: "button",
        style: { ...style.button, WebkitAppRegion: "no-drag", pointerEvents: "auto", whiteSpace: "nowrap", height: "100%", minHeight: 22, fontSize: 13, gap: 5, padding: "0 6px", background: open ? "color-mix(in srgb,#459689 16%,transparent)" : "transparent" },
        children: [
          /* @__PURE__ */ jsx(Icon, { name: "heart", size: 16 }),
          t2("心情")
        ]
      }
    ) }),
    /* @__PURE__ */ jsx(
      PopoverContent,
      {
        align: "end",
        sticky: "always",
        collisionPadding: 10,
        side: "top",
        sideOffset: 10,
        "aria-label": t2("来路心情面板"),
        style: { width: "min(374px, calc(100vw - 24px))", maxHeight: "min(630px, calc(100vh - 68px))", overflowY: "auto", padding: "16px 18px", borderRadius: 17, WebkitAppRegion: "no-drag", boxShadow: "0 12px 42px #0002" },
        children: open && /* @__PURE__ */ jsx(Sheet, { onLanguage, session, gate, busy, close: () => setOpen(false) }, JSON.stringify([connection, profile, session, owner, gate]))
      }
    )
  ] });
}
const t = translator(fallback);
var stdin_default = {
  id: "behavior_layer",
  name: t("来路 · 心情面板"),
  description: t("在状态栏查看当前会话的心情、活动意愿、探索与成长记录。"),
  register(ctx) {
    ctx.register({ id: "mood", area: "statusBar.right", order: 30, render: () => /* @__PURE__ */ jsx(Heart, {}) });
  }
};
export {
  stdin_default as default
};
