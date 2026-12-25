import { Fragment, jsx, jsxs } from "react/jsx-runtime";
import React, { useState, useEffect, useRef } from "react";
import { host, useValue, Popover, PopoverTrigger, PopoverContent } from "@hermes/plugin-sdk";
const shades = ["#429489", "#CF8852", "#6895BA", "#B79460", "#BD7889"];
const axes = { curiosity: "好奇", enjoyment: "享受", groundedness: "踏实", concern: "担忧", frustration: "受挫" };
const modes = { conversation: "交谈", technical_work: "工作", exploration: "探索", creative_work: "创作" };
const actions = { notes: "手记", studio: "创作", stance: "立场", read: "探索阅读", choice: "偏好选择", proposal: "成长提议", journal: "兴趣与判断" };
const journalState = { pending: "等本轮回复完成后保存。", saved: "最近一条记录已保存。", conflict: "旧版本已经变化，本轮没有覆盖它。", duplicate: "已有同一条记录。", skipped: "本轮未保存，旧记录保留。", unavailable: "这次记录未能写入。" };
const tone = { brighter: "轻快", steady: "平稳", heavier: "沉重" };
const tips = { draft: "选中一段本地对话后，心情会随会话切换。", empty: "这里还没有已完成的记录。", off: "当前配置已关闭心情记录。", loading: "正在读取本地状态…", unavailable: "暂时读不到这个会话的状态。", other: "心情面板只读取本机默认配置。", offline: "网关尚未连接，等待恢复。" };
const style = {
  root: { fontSize: 14, lineHeight: 1.5, textAlign: "left", color: "inherit", fontFamily: "inherit", fontVariantNumeric: "tabular-nums" },
  muted: { color: "inherit", opacity: 0.71, fontSize: 12.5 },
  row: { display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 },
  button: { cursor: "pointer", background: "transparent", border: 0, color: "inherit", fontFamily: "inherit", display: "flex", alignItems: "center", justifyContent: "center", padding: "5px", borderRadius: 7 },
  card: { padding: "13px 14px", borderRadius: 13, background: "color-mix(in srgb,currentColor 5%,transparent)" },
  line: { borderBottom: "1px solid color-mix(in srgb,currentColor 10%,transparent)", padding: "10px 1px" }
};
function Icon({ name, size = 17 }) {
  const glyphs = { heart: "M3 11C-1 4 7 1 12 7C17 1 25 4 21 11C19 15 16 18 12 21C8 18 5 15 3 11ZM3 12H8L10 9L13 15L15 12H21", refresh: "M20 11a8 8 0 1 0-2 6M20 4v7h-7", close: "M6 6l12 12M6 18L18 6" };
  return /* @__PURE__ */ jsx("svg", { "aria-hidden": "true", viewBox: "0 0 24 24", width: size, height: size, fill: "none", stroke: "currentColor", strokeWidth: "1.75", strokeLinecap: "round", strokeLinejoin: "round", children: /* @__PURE__ */ jsx("path", { d: glyphs[name] }) });
}
function Pulse({ value }) {
  const active = typeof value === "number";
  return /* @__PURE__ */ jsxs("div", { style: { position: "relative", width: 86, height: 86, flexShrink: 0 }, children: [
    /* @__PURE__ */ jsxs("svg", { width: "86", height: "86", viewBox: "0 0 86 86", "aria-hidden": "true", children: [
      /* @__PURE__ */ jsx("circle", { cx: "43", cy: "43", r: "36", stroke: "currentColor", opacity: ".1", strokeWidth: "6", fill: "none" }),
      active && /* @__PURE__ */ jsx("circle", { cx: "43", cy: "43", r: "36", transform: "rotate(-90 43 43)", stroke: value >= 50 ? shades[0] : shades[4], strokeLinecap: "round", strokeWidth: "6", strokeDasharray: value * 2.262 + " 227", fill: "none" })
    ] }),
    /* @__PURE__ */ jsxs("div", { style: { position: "absolute", inset: 0, display: "grid", placeContent: "center", textAlign: "center" }, children: [
      /* @__PURE__ */ jsx("b", { style: { fontSize: 22, lineHeight: 1.2 }, children: active ? value : "—" }),
      /* @__PURE__ */ jsx("span", { style: { ...style.muted, fontSize: 11 }, children: "愉悦度" })
    ] })
  ] });
}
function Meter({ name, n, color }) {
  return /* @__PURE__ */ jsxs("div", { style: { display: "grid", gridTemplateColumns: "40px 1fr 36px", alignItems: "center", gap: 12, marginTop: 10 }, children: [
    /* @__PURE__ */ jsx("span", { children: name }),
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
      /* @__PURE__ */ jsxs("div", { children: [
        /* @__PURE__ */ jsx("div", { style: style.muted, children: modes[a] || "当前会话" }),
        /* @__PURE__ */ jsx("div", { style: { fontSize: 19, fontWeight: 600, margin: "2px 0" }, children: top || (d.happiness != null ? "平稳" : "暂无自评") }),
        /* @__PURE__ */ jsx("div", { style: style.muted, children: v == null ? "活动意愿未记录" : modes[a] + "意愿  " + v + "%" })
      ] })
    ] }),
    /* @__PURE__ */ jsx("div", { style: { padding: "5px 3px 15px" }, children: Object.keys(axes).map((k, i) => /* @__PURE__ */ jsx(Meter, { name: axes[k], n: d.emotions?.[k], color: shades[i] }, k)) }),
    /* @__PURE__ */ jsx("div", { style: { ...style.row, ...style.card }, children: ["engagement_delta", "caution_delta"].map((k, i) => /* @__PURE__ */ jsxs("div", { style: { flex: 1 }, children: [
      /* @__PURE__ */ jsx("div", { style: style.muted, children: i ? "检查带来的谨慎变化" : "检查带来的投入变化" }),
      /* @__PURE__ */ jsx("b", { style: { fontSize: 17 }, children: typeof d.checks?.[k] === "number" ? "+" + d.checks[k].toFixed(3) : "—" })
    ] }, k)) }),
    /* @__PURE__ */ jsx("p", { style: { ...style.muted, margin: "10px 2px 0" }, children: "自评随时间淡化。检查只影响表达，不改变执行权限。" })
  ] });
}
function History({ data: d }) {
  const rows = d.history || [];
  const points = rows.filter((v) => v.happiness != null);
  return /* @__PURE__ */ jsxs(Fragment, { children: [
    /* @__PURE__ */ jsxs("div", { style: { ...style.row, marginBottom: 8 }, children: [
      /* @__PURE__ */ jsx("b", { children: "近期变化" }),
      /* @__PURE__ */ jsxs("span", { style: style.muted, children: [
        rows.length,
        " 次记录"
      ] })
    ] }),
    points.length > 1 && /* @__PURE__ */ jsxs("svg", { "aria-label": "愉悦度记录", viewBox: "0 0 300 70", style: { width: "100%", display: "block", background: "color-mix(in srgb,#459689 8%,transparent)", borderRadius: 10 }, children: [
      /* @__PURE__ */ jsx("path", { d: "M6 35H294", stroke: "currentColor", strokeOpacity: ".20", strokeDasharray: "4 5" }),
      /* @__PURE__ */ jsx("polyline", { stroke: shades[0], strokeWidth: "2.5", strokeLinejoin: "round", strokeLinecap: "round", fill: "none", points: points.map((v, i) => 8 + 284 * i / (points.length - 1) + "," + (35 - (v.happiness - 50) * 2.4)).join(" ") })
    ] }),
    !rows.length && /* @__PURE__ */ jsx("div", { style: style.card, children: "还没有可显示的轨迹" }),
    rows.slice().reverse().map((v, i) => /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
      /* @__PURE__ */ jsxs("div", { children: [
        /* @__PURE__ */ jsx("div", { children: [modes[v.activity], axes[v.axis], axes[v.secondary], tone[v.tone]].filter(Boolean).join(" · ") }),
        /* @__PURE__ */ jsxs("div", { style: style.muted, children: [
          new Date(v.time * 1e3).toLocaleString("zh-CN", { month: "numeric", day: "numeric", hour: "2-digit", minute: "2-digit" }),
          "　",
          v.actions.map((k) => actions[k]).join(" / ")
        ] })
      ] }),
      /* @__PURE__ */ jsx("b", { children: v.happiness ?? "—" })
    ] }, i))
  ] });
}
const practiceLabels = { waiting: "积累经历", trial: "试用中", kept: "决定保留", review: "等待回看", reconsider: "有反例，已停止提示", expired: "试用已结束", paused: "已暂停", withdrawn: "已撤回" };
const preferenceLabels = { pending: "等待本轮完成", trial: "已开始试用", adopted: "已采纳", suspended: "已暂停", counter: "已记下反对意见", skipped: "未保存", unavailable: "暂时无法确认", held: "暂缓试用", expired: "试用到期", exhausted: "已用完试用次数", conflict: "与已有偏好不同，未覆盖", candidate: "等待更多依据", retired: "已撤回" };
function RecentGrowth({ data: d }) {
  const m = d.practice_status;
  const phase = practiceLabels[m?.phase];
  const feedback = preferenceLabels[d.preference_status];
  if (!phase && !feedback) return null;
  const quiet = ["withdrawn", "reconsider", "paused", "expired"].includes(m?.phase);
  return /* @__PURE__ */ jsxs("section", { "aria-label": "本次会话的成长回执", style: { ...style.card, marginBottom: 10, background: "color-mix(in srgb,#459689 9%,transparent)" }, children: [
    /* @__PURE__ */ jsxs("div", { style: { ...style.row, marginBottom: 8 }, children: [
      /* @__PURE__ */ jsx("b", { children: "最近的变化" }),
      /* @__PURE__ */ jsx("span", { style: style.muted, children: "本次会话" })
    ] }),
    phase && /* @__PURE__ */ jsxs(Fragment, { children: [
      /* @__PURE__ */ jsxs("div", { style: style.row, children: [
        /* @__PURE__ */ jsx("span", { style: style.muted, children: "它尝试的方法" }),
        /* @__PURE__ */ jsx("b", { style: { fontSize: 13 }, children: phase })
      ] }),
      /* @__PURE__ */ jsx("div", { style: { display: "grid", gridTemplateColumns: "repeat(3,1fr)", margin: "11px 0 8px", gap: 6 }, children: [[m.independent_sessions, "独立会话"], [m.offers, "收到提示"], [m.acted_after_offer, "随后尝试"]].map(([n, label]) => /* @__PURE__ */ jsxs("div", { style: { display: "grid", textAlign: "center", gap: 1, borderRadius: 9, background: "color-mix(in srgb,currentColor 4%,transparent)", padding: "7px 0" }, children: [
        /* @__PURE__ */ jsx("b", { style: { fontSize: 18, fontWeight: 600 }, children: Number.isInteger(n) ? n : "—" }),
        /* @__PURE__ */ jsx("span", { style: { ...style.muted, fontSize: 11.5 }, children: label })
      ] }, label)) }),
      /* @__PURE__ */ jsx("div", { style: style.muted, children: quiet ? "旧经历仍可回看，这个方法不再主动提示。" : "提示后的行动单独统计，不算新的独立支持。" })
    ] }),
    feedback && /* @__PURE__ */ jsxs("div", { style: { ...style.row, marginTop: phase ? 11 : 0 }, children: [
      /* @__PURE__ */ jsx("span", { style: style.muted, children: "你的长期反馈" }),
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
        /* @__PURE__ */ jsx("b", { children: "本次会话" }),
        /* @__PURE__ */ jsxs("span", { style: style.muted, children: [
          d.samples || 0,
          " 轮 · ",
          d.reports || 0,
          " 次自评"
        ] })
      ] }),
      /* @__PURE__ */ jsx("div", { style: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "6px 18px" }, children: Object.entries(actions).map(([k, v]) => /* @__PURE__ */ jsxs("div", { style: style.row, children: [
        /* @__PURE__ */ jsx("span", { style: style.muted, children: v }),
        /* @__PURE__ */ jsx("b", { children: d.actions?.[k] ?? "—" })
      ] }, k)) })
    ] }),
    /* @__PURE__ */ jsxs("div", { style: { ...style.card, marginTop: 10 }, children: [
      /* @__PURE__ */ jsxs("div", { style: style.row, children: [
        /* @__PURE__ */ jsx("b", { children: "兴趣与自我判断" }),
        /* @__PURE__ */ jsx("span", { style: style.muted, children: d.journal == null ? "—" : d.journal ? "已启用" : "未开启" })
      ] }),
      /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 5 }, children: journalState[d.journal_status] || "想回看时，可以请它翻一翻以前的选择。" })
    ] }),
    /* @__PURE__ */ jsx("div", { style: { marginTop: 10 }, children: [["手记与原文批注", flags.notes], ["工作室与草稿", flags.studio], ["选择、修订与撤回", flags.stance], ["长期偏好", d.growth], ["本地探索素材", d.materials > 0]].map(([label, on], i) => /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
      /* @__PURE__ */ jsx("span", { children: label }),
      /* @__PURE__ */ jsx("span", { style: style.muted, children: on == null || i === 4 && d.materials == null ? "—" : on ? i === 4 ? d.materials + " 篇" : "已启用" : "未开启" })
    ] }, label)) }),
    feedbackHint(d.preference_status),
    /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 10 }, children: "工具按轮次计数。这里不展示私密标题、原稿或判断正文。" })
  ] });
}
const decisionLabels = { returned_text: "又写下了原来的选择", repeated_text: "再次写下相同的选择", changed_text: "这次的选择有变化", single_text: "写下了一次选择" };
const outcomeLabels = { met: "符合预期", partial: "部分符合", missed: "与预期不同", unknown: "还无法判断" };
const entryLabels = { start: "开始记录", revisit: "回看", revise: "修订", pause: "暂停", resume: "继续", withdraw: "撤回", reassess: "补充自评", respond: "回应问题", amend_answer: "更正回答" };
function LookingBack({ data: d }) {
  if (!d.journal) return /* @__PURE__ */ jsx("p", { style: style.muted, children: d.journal === false ? "兴趣与自我判断已关闭。" : "请先选中可用的本机私聊。" });
  const receipt = d.review_status;
  const trail = receipt?.comparison;
  const repeat = trail?.kind === "returned_text";
  const points = trail?.revisions?.filter?.((n) => Number.isInteger(n) && n > 0).slice(0, 3) || [];
  const decision = decisionLabels[trail?.kind];
  const outcome = outcomeLabels[receipt?.assessment];
  const previous = receipt?.operation === "reassess" && Number.isInteger(receipt.previous_assessment) && outcomeLabels[receipt.previous_outcome];
  const op = entryLabels[receipt?.operation];
  const amended = receipt?.operation === "amend_answer" && Number.isInteger(receipt.previous_response) && receipt.previous_response > receipt.question_of && receipt.previous_response < receipt.revision;
  const response = (receipt?.operation === "respond" || amended) && Number.isInteger(receipt.question_of) && receipt.question_of > 0 && receipt.question_of < receipt.revision && (receipt.resolution === "answered" ? amended ? "已更新回答" : "已写下回答" : receipt.resolution === "set_aside" ? "决定不再追问" : amended && receipt.resolution === "uncertain" ? "改为暂不确定" : null);
  const timed = receipt?.operation === "pause" && Number.isInteger(receipt.days) && receipt.days >= 1 && receipt.days <= 90;
  const labels = repeat ? ["较早的选择", "中途改选", "再次选择"] : points.length === 1 ? ["这次"] : ["此前", "这次"];
  return /* @__PURE__ */ jsxs(Fragment, { children: [
    /* @__PURE__ */ jsxs("div", { style: { ...style.row, marginBottom: 10 }, children: [
      /* @__PURE__ */ jsx("b", { children: "本次会话的最近一笔" }),
      op && /* @__PURE__ */ jsxs("span", { style: style.muted, children: [
        op,
        " · 第 ",
        receipt.revision,
        " 版"
      ] })
    ] }),
    !op ? /* @__PURE__ */ jsxs("div", { style: style.card, children: [
      "本次连接还没有可展示的记录。",
      /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 7 }, children: "可以翻阅之前的经历，也可以暂时不记下任何事。" })
    ] }) : /* @__PURE__ */ jsxs(Fragment, { children: [
      decision && points.length > 0 && /* @__PURE__ */ jsxs("section", { "aria-label": "选择的版本变化", style: { ...style.card, background: "color-mix(in srgb,#429489 9%,transparent)" }, children: [
        /* @__PURE__ */ jsx("b", { children: decision }),
        /* @__PURE__ */ jsx("div", { style: { display: "flex", alignItems: "flex-start", margin: "17px 0 12px" }, children: points.map((n, i) => {
          const same = i === 0 || repeat && i === 2 || trail.kind === "repeated_text";
          return /* @__PURE__ */ jsxs("div", { style: { position: "relative", textAlign: "center", flex: 1 }, children: [
            i !== 0 && /* @__PURE__ */ jsx("span", { "aria-hidden": "true", style: { position: "absolute", width: "calc(100% - 36px)", left: "calc(-50% + 18px)", top: 14, height: 1, background: "currentColor", opacity: 0.25 } }),
            /* @__PURE__ */ jsx("div", { style: { margin: "0 auto 5px", borderRadius: "50%", width: 29, height: 29, boxSizing: "border-box", border: "2px solid " + (same ? shades[0] : shades[1]), display: "grid", placeItems: "center", fontSize: n >= 100 ? 10 : 12, fontWeight: 600 }, children: n }),
            /* @__PURE__ */ jsx("span", { style: { ...style.muted, fontSize: 11.5 }, children: labels[i] })
          ] }, i);
        }) }),
        /* @__PURE__ */ jsx("div", { style: style.muted, children: repeat ? "前后用词相同。两次选择的理由可能不同。" : "数字是记录的版本号，只比较明确写下的选择。" })
      ] }),
      outcome && /* @__PURE__ */ jsxs("div", { style: { ...style.card, marginTop: 9 }, children: [
        /* @__PURE__ */ jsxs("div", { style: style.row, children: [
          /* @__PURE__ */ jsxs("span", { style: style.muted, children: [
            "回看第 ",
            receipt.review_of,
            " 版的预期"
          ] }),
          /* @__PURE__ */ jsx("b", { children: outcome })
        ] }),
        previous && /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
          /* @__PURE__ */ jsxs("span", { style: style.muted, children: [
            "第 ",
            receipt.previous_assessment,
            " 版自评已保留"
          ] }),
          /* @__PURE__ */ jsx("span", { children: previous })
        ] }),
        /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 5 }, children: "这是它事后的自评。若两次记录都关联了同一份原稿，可以在私聊里问“前后两版改了什么？”" })
      ] }),
      receipt.expected && /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
        /* @__PURE__ */ jsx("span", { children: "留下新的预期" }),
        /* @__PURE__ */ jsx("span", { style: style.muted, children: "待回看" })
      ] }),
      response && /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
        /* @__PURE__ */ jsxs("span", { children: [
          "第 ",
          receipt.question_of,
          " 版的问题"
        ] }),
        /* @__PURE__ */ jsx("b", { children: response })
      ] }),
      amended && response && /* @__PURE__ */ jsxs("div", { style: { ...style.muted, marginTop: 5 }, children: [
        "第 ",
        receipt.previous_response,
        " 版的回答仍保留，可在私聊中核对更正依据。"
      ] }),
      receipt.asked === true && /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.line }, children: [
        /* @__PURE__ */ jsx("span", { children: "留下新的问题" }),
        /* @__PURE__ */ jsx("span", { style: style.muted, children: "可在私聊中回看" })
      ] }),
      timed ? /* @__PURE__ */ jsxs("section", { style: style.card, "aria-label": "话题暂放回执", children: [
        /* @__PURE__ */ jsxs("b", { children: [
          "暂放 ",
          receipt.days,
          " 天"
        ] }),
        /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 7 }, children: "到时可以在私聊里问“哪些话题到时间了？” 话题仍会暂停，不会自动提醒或恢复。" })
      ] }) : !decision && !outcome && !receipt.expected && !response && receipt.asked !== true && /* @__PURE__ */ jsxs("div", { style: style.card, children: [
        "已保存本次",
        op,
        "。可以在私聊中查看对应的经历。"
      ] })
    ] }),
    /* @__PURE__ */ jsxs("details", { style: { ...style.card, marginTop: 12 }, children: [
      /* @__PURE__ */ jsx("summary", { style: { cursor: "pointer", fontWeight: 600 }, children: "可以怎样问它" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 9 }, children: "“你当初为什么这么选？后来哪一次改变了想法？”" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: "“找一件你预料错的事，回到当时的记录看看。”" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: "“有没有当时还无法判断的预期？能对照原稿吗？”" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: "“哪一次你改过判断？后来多了什么线索？”" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: "“你当时留下的问题，后来怎么答的？还有哪些没有答复？”" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: "“上次的回答还算数吗？哪一次改过，为什么？”" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: "“经历工具有哪些操作？只看用法，不翻旧记录。”" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: "“从最初那个问题到现在，你是怎么一路问下来的？”" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: "“你还在哪件事上用过这份原稿？当时是怎么想的？”" }),
      /* @__PURE__ */ jsx("div", { style: { fontSize: 13, marginTop: 8 }, children: "“恢复备份后，批量核验关联的原稿。只给统计，不展示原文。”" })
    ] }),
    /* @__PURE__ */ jsx("p", { style: { ...style.muted, margin: "11px 0 0" }, children: "这里只显示保存时的回执，重启后清空。标题、正文和原稿留在私聊里。" })
  ] });
}
function feedbackHint(status) {
  if (!["suspended", "conflict", "expired", "exhausted"].includes(status)) return null;
  return /* @__PURE__ */ jsx("div", { style: { ...style.muted, marginTop: 10 }, children: "改变想法时可以明确说“以后工作时，改为先列计划”。新版本会重新试用。" });
}
const receiptText = { not_recorded: "本轮未新增经历或心情样本。", waiting: "这轮正在等待完成回执。", plain: "本轮已记录活动，模型没有自评。", rated: "本轮已记录活动和自评。", skip: "本轮未重复记录。", busy: "本轮记录繁忙，已跳过。", mismatch: "本轮未完整结束或回复有变动，未采样。", timeout: "等待本轮完成回执超时，未采样。", unavailable: "本轮记录服务暂不可用。" };
function Sheet({ session, gate, busy, close }) {
  const [data, setData] = useState({ status: "loading" });
  const [tab, setTab] = useState(0);
  const [refresh, setRefresh] = useState(0);
  useEffect(() => {
    if (gate) return;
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
  }, [session, gate, refresh, busy]);
  const d = gate ? { status: gate } : data;
  return /* @__PURE__ */ jsxs("div", { style: style.root, "data-persona": "0.1.0", children: [
    /* @__PURE__ */ jsxs("div", { style: style.row, children: [
      /* @__PURE__ */ jsxs("div", { style: { ...style.row, gap: 9 }, children: [
        /* @__PURE__ */ jsx("span", { style: { color: shades[0] }, children: /* @__PURE__ */ jsx(Icon, { name: "heart", size: 22 }) }),
        /* @__PURE__ */ jsx("b", { style: { fontSize: 17 }, children: "心情面板" }),
        /* @__PURE__ */ jsx("span", { style: style.muted, children: "来路" })
      ] }),
      /* @__PURE__ */ jsxs("div", { style: style.row, children: [
        /* @__PURE__ */ jsx("button", { type: "button", title: "刷新", "aria-label": "刷新心情", style: style.button, onClick: () => setRefresh((x) => x + 1), children: /* @__PURE__ */ jsx(Icon, { name: "refresh" }) }),
        /* @__PURE__ */ jsx("button", { type: "button", title: "关闭", "aria-label": "关闭面板", style: style.button, onClick: close, children: /* @__PURE__ */ jsx(Icon, { name: "close" }) })
      ] })
    ] }),
    /* @__PURE__ */ jsx("div", { style: { display: "flex", borderBottom: "1px solid color-mix(in srgb,currentColor 12%,transparent)", margin: "10px 0 14px" }, children: ["此刻", "轨迹", "成长", "回望"].map((text, i) => /* @__PURE__ */ jsx("button", { type: "button", "aria-pressed": i === tab, onClick: () => setTab(i), style: { ...style.button, flex: 1, fontSize: 14, padding: "7px 0", borderBottom: "2px solid " + (i === tab ? shades[0] : "transparent"), borderRadius: 0, fontWeight: tab === i ? 650 : 400, opacity: i === tab ? 1 : 0.7 }, children: text }, text)) }),
    tips[d.status] && /* @__PURE__ */ jsx("p", { role: "status", style: { ...style.muted, margin: "0 0 10px" }, children: tips[d.status] }),
    tab === 0 && receiptText[d.receipt] && /* @__PURE__ */ jsx("p", { style: { ...style.muted, margin: "0 0 8px" }, children: receiptText[d.receipt] }),
    tab === 0 ? /* @__PURE__ */ jsx(Now, { data: d }) : tab === 1 ? /* @__PURE__ */ jsx(History, { data: d }) : tab === 2 ? /* @__PURE__ */ jsx(Growth, { data: d }) : /* @__PURE__ */ jsx(LookingBack, { data: d }),
    /* @__PURE__ */ jsxs("div", { style: { ...style.row, ...style.muted, marginTop: 15, fontSize: 11.5 }, children: [
      /* @__PURE__ */ jsx("span", { children: "AI 表达状态 · 仅当前会话" }),
      /* @__PURE__ */ jsx("span", { children: d.version ? "v" + d.version : "本地只读" })
    ] })
  ] });
}
function Heart() {
  const [open, setOpen] = useState(false);
  const s = host.state;
  const session = useValue(s.focusedSessionId), owner = useValue(s.focusedSessionOwner);
  const connection = useValue(s.connectionId), profile = useValue(s.gatewayProfile);
  const gateway = useValue(s.gateway), busy = useValue(s.busy);
  const gate = gateway !== "open" ? "offline" : profile !== "default" || session && (!owner || owner.profile !== profile || owner.connectionId !== connection) ? "other" : "";
  return /* @__PURE__ */ jsxs(Popover, { open, onOpenChange: setOpen, children: [
    /* @__PURE__ */ jsx(PopoverTrigger, { asChild: true, children: /* @__PURE__ */ jsxs(
      "button",
      {
        title: "心情面板 · 来路",
        "aria-label": "心情面板",
        type: "button",
        style: { ...style.button, WebkitAppRegion: "no-drag", pointerEvents: "auto", whiteSpace: "nowrap", height: "100%", minHeight: 22, fontSize: 13, gap: 5, padding: "0 6px", background: open ? "color-mix(in srgb,#459689 16%,transparent)" : "transparent" },
        children: [
          /* @__PURE__ */ jsx(Icon, { name: "heart", size: 16 }),
          "心情"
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
        "aria-label": "来路心情面板",
        style: { width: "min(374px, calc(100vw - 24px))", maxHeight: "min(630px, calc(100vh - 68px))", overflowY: "auto", padding: "16px 18px", borderRadius: 17, WebkitAppRegion: "no-drag", boxShadow: "0 12px 42px #0002" },
        children: open && /* @__PURE__ */ jsx(Sheet, { session, gate, busy, close: () => setOpen(false) }, JSON.stringify([connection, profile, session, owner, gate]))
      }
    )
  ] });
}
var stdin_default = {
  id: "behavior_layer",
  name: "来路 · 心情面板",
  description: "在状态栏查看当前会话的心情、活动意愿、探索与成长记录。",
  register(ctx) {
    ctx.register({ id: "mood", area: "statusBar.right", order: 30, render: () => /* @__PURE__ */ jsx(Heart, {}) });
  }
};
export {
  stdin_default as default
};
