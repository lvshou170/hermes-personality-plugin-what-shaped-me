import React,{useState,useEffect,useRef} from 'react'
import {host,useValue,Popover,PopoverTrigger,PopoverContent} from '@hermes/plugin-sdk'

const shades=['#429489','#CF8852','#6895BA','#B79460','#BD7889']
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
  "切换失败，请重试。": ["Couldn’t switch languages. Try again.", "言語が切り替わりませんでした。もう一度お試しください。"],
}

const locales={zh:'zh-CN',en:'en-US',ja:'ja-JP'}
const systemLanguage=typeof navigator==='undefined'?'zh':navigator.language.split('-')[0]
const fallback=Object.hasOwn(locales,systemLanguage)?systemLanguage:'zh'
function translator(lang) {
  return (key,...args)=>{
    const message=lang==='zh'?key:strings[key][lang==='ja'?1:0]
    return message.replace(/\{(\d+)\}/g,(_,index)=>String(args[index]))
  }
}

const style = {
  root:{overflowWrap:'anywhere',fontSize:14,lineHeight:1.5,textAlign:'left',color:'inherit',fontFamily:'inherit',fontVariantNumeric:'tabular-nums'},
  muted:{color:'inherit',opacity:.71,fontSize:12.5},
  row:{display:'flex',flexWrap:'wrap',alignItems:'center',justifyContent:'space-between',gap:8},
  button:{cursor:'pointer',background:'transparent',border:0,color:'inherit',fontFamily:'inherit',display:'flex',alignItems:'center',justifyContent:'center',padding:'5px',borderRadius:7},
  card:{padding:'13px 14px',borderRadius:13,background:'color-mix(in srgb,currentColor 5%,transparent)'},
  line:{borderBottom:'1px solid color-mix(in srgb,currentColor 10%,transparent)',padding:'10px 1px'}
}

function Icon({name,size=17}) {
  const glyphs={heart:'M3 11C-1 4 7 1 12 7C17 1 25 4 21 11C19 15 16 18 12 21C8 18 5 15 3 11ZM3 12H8L10 9L13 15L15 12H21',refresh:'M20 11a8 8 0 1 0-2 6M20 4v7h-7',close:'M6 6l12 12M6 18L18 6'}
  return <svg aria-hidden="true" viewBox="0 0 24 24" width={size} height={size} fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"><path d={glyphs[name]}/></svg>
}

function makeView(lang){
  const t=translator(lang)
  const axes={curiosity:t("好奇"),enjoyment:t("享受"),groundedness:t("踏实"),concern:t("担忧"),frustration:t("受挫")}
  const drive={conversation:'Up for a chat',technical_work:'Ready to work',exploration:'Keen to explore',creative_work:'In the mood to create'}
  const modes={conversation:t("交谈"),technical_work:t("工作"),exploration:t("探索"),creative_work:t("创作")}
  const actions={notes:t("手记"),studio:t("创作"),stance:t("立场"),read:t("探索阅读"),choice:t("偏好选择"),proposal:t("成长提议"),journal:t("兴趣与判断")}
  const journalState={pending:t("等本轮回复完成后保存。"),saved:t("最近一条记录已保存。"),conflict:t("旧版本已经变化，本轮没有覆盖它。"),duplicate:t("已有同一条记录。"),skipped:t("本轮未保存，旧记录保留。"),unavailable:t("这次记录未能写入。")}
  const tone={brighter:t("轻快"),steady:t("平稳"),heavier:t("沉重")}
  const tips={draft:t("选中一段本地对话后，心情会随会话切换。"),empty:t("这里还没有已完成的记录。"),off:t("当前配置已关闭心情记录。"),loading:t("正在读取本地状态…"),unavailable:t("暂时读不到这个会话的状态。"),other:t("心情面板只读取本机默认配置。"),offline:t("网关尚未连接，等待恢复。")}
  function Pulse({value}) {
    const active=typeof value==='number'
    return <div style={{position:'relative',width:86,height:86,flexShrink:0}}>
      <svg width="86" height="86" viewBox="0 0 86 86" aria-hidden="true">
        <circle cx="43" cy="43" r="36" stroke="currentColor" opacity=".1" strokeWidth="6" fill="none"/>
        {active&&<circle cx="43" cy="43" r="36" transform="rotate(-90 43 43)" stroke={value>=50?shades[0]:shades[4]} strokeLinecap="round" strokeWidth="6" strokeDasharray={value*2.262+' 227'} fill="none"/>}
      </svg>
      <div style={{position:'absolute',inset:0,display:'grid',placeContent:'center',textAlign:'center'}}>
        <b style={{fontSize:22,lineHeight:1.2}}>{active?value:'—'}</b>
        <span style={{...style.muted,fontSize:11}}>{t("愉悦度")}</span>
      </div>
    </div>
  }

  function Meter({name,n,color}) {
    return <>
      <span style={{whiteSpace:'nowrap'}}>{name}</span>
      <div style={{borderRadius:6,overflow:'hidden',height:6,background:'color-mix(in srgb,currentColor 9%,transparent)'}}>
        <div style={{height:6,borderRadius:6,width:(n??0)+'%',background:color}}/>
      </div>
      <span style={{...style.muted,textAlign:'right'}}>{n==null?'—':n+'%'}</span>
    </>
  }

  function Now({data:d}) {
    const a=d.activity, v=d.willingness?.[a]
    const leading=Object.keys(axes).filter(k=>d.emotions?.[k]>0).sort((x,y)=>d.emotions[y]-d.emotions[x])
    const top=leading.slice(0,2).filter((k,i)=>i===0||d.emotions[k]>=8).map(k=>axes[k]).join(' · ')
    return <>
      <div style={{...style.row,...style.card,justifyContent:'flex-start',gap:18,background:'color-mix(in srgb,#459689 10%,transparent)'}}>
        <Pulse value={d.happiness}/>
        <div style={{flex:1,minWidth:0}}>
          <div style={style.muted}>{modes[a]||t("当前会话")}</div>
          <div style={{fontSize:lang==='en'?16:19,fontWeight:600,margin:'2px 0',textWrap:'balance'}}>{top|| (d.happiness!=null?t("平稳"):t("暂无自评"))}</div>
          <div style={style.muted}>{v==null?t("活动意愿未记录"):(lang==='en'?(drive[a]||'Motivation')+' ':modes[a]+t("意愿  "))+v+'%'}</div>
        </div>
      </div>
      <div style={{display:'grid',gridTemplateColumns:'max-content minmax(0,1fr) max-content',alignItems:'center',gap:'10px 12px',padding:'15px 3px'}}>
        {Object.keys(axes).map((k,i)=><Meter key={k} name={axes[k]} n={d.emotions?.[k]} color={shades[i]}/>)}
      </div>
      <div style={{...style.row,...style.card}}>
        {['engagement_delta','caution_delta'].map((k,i)=><div key={k} style={{flex:1}}>
          <div style={style.muted}>{i?t("检查带来的谨慎变化"):t("检查带来的投入变化")}</div>
          <b style={{fontSize:17}}>{typeof d.checks?.[k]==='number'?'+'+d.checks[k].toFixed(3):'—'}</b>
        </div>)}
      </div>
      <p style={{...style.muted,margin:'10px 2px 0'}}>{t("自评随时间淡化。检查只影响表达，不改变执行权限。")}</p>
    </>
  }

  function History({data:d}) {
    const rows=d.history||[]
    const points=rows.filter(v=>v.happiness!=null)
    return <>
      <div style={{...style.row,marginBottom:8}}><b>{t("近期变化")}</b><span style={style.muted}>{t("{0} 次记录",rows.length)}</span></div>
      {points.length>1&&<svg aria-label={t("愉悦度记录")} viewBox="0 0 300 70" style={{width:'100%',display:'block',background:'color-mix(in srgb,#459689 8%,transparent)',borderRadius:10}}>
        <path d="M6 35H294" stroke="currentColor" strokeOpacity=".20" strokeDasharray="4 5"/>
        <polyline stroke={shades[0]} strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" fill="none" points={points.map((v,i)=>(8+284*i/(points.length-1))+','+(35-(v.happiness-50)*2.4)).join(' ')}/>
      </svg>}
      {!rows.length&&<div style={style.card}>{t("还没有可显示的轨迹")}</div>}
      {rows.slice().reverse().map((v,i)=><div key={i} style={{...style.row,...style.line}}>
        <div><div>{[modes[v.activity],axes[v.axis],axes[v.secondary],tone[v.tone]].filter(Boolean).join(' · ')}</div>
          <div style={style.muted}>{new Date(v.time*1000).toLocaleString(locales[lang],{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})}　{v.actions.map(k=>actions[k]).join(' / ')}</div></div>
        <b>{v.happiness??'—'}</b>
      </div>)}
    </>
  }

  const practiceLabels={waiting:t("积累经历"),trial:t("试用中"),kept:t("决定保留"),review:t("等待回看"),reconsider:t("有反例，已停止提示"),expired:t("试用已结束"),paused:t("已暂停"),withdrawn:t("已撤回")}
  const preferenceLabels={pending:t("等待本轮完成"),trial:t("已开始试用"),adopted:t("已采纳"),suspended:t("已暂停"),counter:t("已记下反对意见"),skipped:t("未保存"),unavailable:t("暂时无法确认"),held:t("暂缓试用"),expired:t("试用到期"),exhausted:t("已用完试用次数"),conflict:t("与已有偏好不同，未覆盖"),candidate:t("等待更多依据"),retired:t("已撤回")}

  function RecentGrowth({data:d}) {
    const m=d.practice_status
    const phase=practiceLabels[m?.phase]
    const feedback=preferenceLabels[d.preference_status]
    if(!phase&&!feedback)return null
    const quiet=['withdrawn','reconsider','paused','expired'].includes(m?.phase)
    return <section aria-label={t("本次会话的成长回执")} style={{...style.card,marginBottom:10,background:'color-mix(in srgb,#459689 9%,transparent)'}}>
      <div style={{...style.row,marginBottom:8}}><b>{t("最近的变化")}</b><span style={style.muted}>{t("本次会话")}</span></div>
      {phase&&<>
        <div style={style.row}><span style={style.muted}>{t("它尝试的方法")}</span><b style={{fontSize:13}}>{phase}</b></div>
        <div style={{display:'grid',gridTemplateColumns:'repeat(3,1fr)',margin:'11px 0 8px',gap:6}}>
          {[[m.independent_sessions,t("独立会话")],[m.offers,t("收到提示")],[m.acted_after_offer,t("随后尝试")]].map(([n,label])=>
            <div key={label} style={{display:'grid',textAlign:'center',gap:1,borderRadius:9,background:'color-mix(in srgb,currentColor 4%,transparent)',padding:'7px 0'}}>
              <b style={{fontSize:18,fontWeight:600}}>{Number.isInteger(n)?n:'—'}</b><span style={{...style.muted,fontSize:11.5}}>{label}</span>
            </div>)}
        </div>
        <div style={style.muted}>{quiet?t("旧经历仍可回看，这个方法不再主动提示。"):t("提示后的行动单独统计，不算新的独立支持。")}</div>
      </>}
      {feedback&&<div style={{...style.row,marginTop:phase?11:0}}><span style={style.muted}>{t("你的长期反馈")}</span><b style={{fontSize:13}}>{feedback}</b></div>}
    </section>
  }

  function Growth({data:d}) {
    const flags=d.switches||{}
    return <>
      <RecentGrowth data={d}/>
      <div style={style.card}>
        <div style={{...style.row,marginBottom:5}}><b>{t("本次会话")}</b><span style={style.muted}>{t("{0} 轮 · {1} 次自评",d.samples||0,d.reports||0)}</span></div>
        <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:'6px 18px'}}>
          {Object.entries(actions).map(([k,v])=><div key={k} style={style.row}><span style={style.muted}>{v}</span><b>{d.actions?.[k]??'—'}</b></div>)}
        </div>
      </div>
      <div style={{...style.card,marginTop:10}}>
        <div style={style.row}><b>{t("兴趣与自我判断")}</b><span style={style.muted}>{d.journal==null?'—':d.journal?t("已启用"):t("未开启")}</span></div>
        <div style={{...style.muted,marginTop:5}}>{journalState[d.journal_status]||t("想回看时，可以请它翻一翻以前的选择。")}</div>
      </div>
      <div style={{marginTop:10}}>
        {[[t("手记与原文批注"),flags.notes],[t("工作室与草稿"),flags.studio],[t("选择、修订与撤回"),flags.stance],[t("长期偏好"),d.growth],[t("本地探索素材"),d.materials>0]].map(([label,on],i)=>
          <div key={label} style={{...style.row,...style.line}}><span>{label}</span><span style={style.muted}>{on==null||i===4&&d.materials==null?'—':on?(i===4?d.materials+t(" 篇"):t("已启用")):t("未开启")}</span></div>)}
      </div>
      {feedbackHint(d.preference_status)}
      <div style={{...style.muted,marginTop:10}}>{t("工具按轮次计数。这里不展示私密标题、原稿或判断正文。")}</div>
    </>
  }

  const decisionLabels={returned_text:t("又写下了原来的选择"),repeated_text:t("再次写下相同的选择"),changed_text:t("这次的选择有变化"),single_text:t("写下了一次选择")}
  const outcomeLabels={met:t("符合预期"),partial:t("部分符合"),missed:t("与预期不同"),unknown:t("还无法判断")}
  const entryLabels={start:t("开始记录"),revisit:t("回看"),revise:t("修订"),pause:t("暂停"),resume:t("继续"),withdraw:t("撤回"),reassess:t("补充自评"),respond:t("回应问题"),amend_answer:t("更正回答")}

  function LookingBack({data:d}){
    if(!d.journal)return <p style={style.muted}>{d.journal===false?t("兴趣与自我判断已关闭。"):t("请先选中可用的本机私聊。")}</p>
    const receipt=d.review_status
    const trail=receipt?.comparison
    const repeat=trail?.kind==='returned_text'
    const points=trail?.revisions?.filter?.(n=>Number.isInteger(n)&&n>0).slice(0,3)||[]
    const decision=decisionLabels[trail?.kind]
    const outcome=outcomeLabels[receipt?.assessment]
    const previous=receipt?.operation==='reassess'&&Number.isInteger(receipt.previous_assessment)&&outcomeLabels[receipt.previous_outcome]
    const op=entryLabels[receipt?.operation]
    const amended=receipt?.operation==='amend_answer'&&Number.isInteger(receipt.previous_response)
      &&receipt.previous_response>receipt.question_of&&receipt.previous_response<receipt.revision
    const response=(receipt?.operation==='respond'||amended)&&Number.isInteger(receipt.question_of)&&receipt.question_of>0&&receipt.question_of<receipt.revision
      &&(receipt.resolution==='answered'?(amended?t("已更新回答"):t("已写下回答")):receipt.resolution==='set_aside'?t("决定不再追问"):amended&&receipt.resolution==='uncertain'?t("改为暂不确定"):null)
    const timed=receipt?.operation==='pause'&&Number.isInteger(receipt.days)&&receipt.days>=1&&receipt.days<=90
    const labels=repeat?[t("较早的选择"),t("中途改选"),t("再次选择")]:points.length===1?[t("这次")]:[t("此前"),t("这次")]
    return <>
      <div style={{...style.row,marginBottom:10}}><b>{t("本次会话的最近一笔")}</b>
        {op&&<span style={style.muted}>{t("{0} · 第 {1} 版",op,receipt.revision)}</span>}
      </div>
      {!op?<div style={style.card}>{t("本次连接还没有可展示的记录。")}
        <div style={{...style.muted,marginTop:7}}>{t("可以翻阅之前的经历，也可以暂时不记下任何事。")}</div>
      </div>:<>
        {decision&&points.length>0&&<section aria-label={t("选择的版本变化")} style={{...style.card,background:'color-mix(in srgb,#429489 9%,transparent)'}}>
          <b>{decision}</b>
          <div style={{display:'flex',alignItems:'flex-start',margin:'17px 0 12px'}}>
            {points.map((n,i)=>{
              const same=i===0||repeat&&i===2||trail.kind==='repeated_text'
              return <div key={i} style={{position:'relative',textAlign:'center',flex:1}}>
                {i!==0&&<span aria-hidden="true" style={{position:'absolute',width:'calc(100% - 36px)',left:'calc(-50% + 18px)',top:14,height:1,background:'currentColor',opacity:.25}}/>}
                <div style={{margin:'0 auto 5px',borderRadius:'50%',width:29,height:29,boxSizing:'border-box',border:'2px solid '+(same?shades[0]:shades[1]),display:'grid',placeItems:'center',fontSize:n>=100?10:12,fontWeight:600}}>{n}</div>
                <span style={{...style.muted,fontSize:11.5}}>{labels[i]}</span>
              </div>
            })}
          </div>
          <div style={style.muted}>{repeat?t("前后用词相同。两次选择的理由可能不同。"):t("数字是记录的版本号，只比较明确写下的选择。")}</div>
        </section>}
        {outcome&&<div style={{...style.card,marginTop:9}}>
          <div style={style.row}><span style={style.muted}>{t("回看第 {0} 版的预期",receipt.review_of)}</span><b>{outcome}</b></div>
          {previous&&<div style={{...style.row,...style.line}}><span style={style.muted}>{t("第 {0} 版自评已保留",receipt.previous_assessment)}</span><span>{previous}</span></div>}
          <div style={{...style.muted,marginTop:5}}>{t("这是它事后的自评。若两次记录都关联了同一份原稿，可以在私聊里问“前后两版改了什么？”")}</div>
        </div>}
        {receipt.expected&&<div style={{...style.row,...style.line}}><span>{t("留下新的预期")}</span><span style={style.muted}>{t("待回看")}</span></div>}
        {response&&<div style={{...style.row,...style.line}}><span>{t("第 {0} 版的问题",receipt.question_of)}</span><b>{response}</b></div>}
        {amended&&response&&<div style={{...style.muted,marginTop:5}}>{t("第 {0} 版的回答仍保留，可在私聊中核对更正依据。",receipt.previous_response)}</div>}
        {receipt.asked===true&&<div style={{...style.row,...style.line}}><span>{t("留下新的问题")}</span><span style={style.muted}>{t("可在私聊中回看")}</span></div>}
        {timed?<section style={style.card} aria-label={t("话题暂放回执")}>
          <b>{t("暂放 {0} 天",receipt.days)}</b>
          <div style={{...style.muted,marginTop:7}}>{t("到时可以在私聊里问“哪些话题到时间了？” 话题仍会暂停，不会自动提醒或恢复。")}</div>
        </section>:!decision&&!outcome&&!receipt.expected&&!response&&receipt.asked!==true&&<div style={style.card}>{t("已保存本次{0}。可以在私聊中查看对应的经历。",op)}</div>}
      </>}
      <details style={{...style.card,marginTop:12}}>
        <summary style={{cursor:'pointer',fontWeight:600}}>{t("可以怎样问它")}</summary>
        <div style={{fontSize:13,marginTop:9}}>{t("“你当初为什么这么选？后来哪一次改变了想法？”")}</div>
        <div style={{fontSize:13,marginTop:8}}>{t("“找一件你预料错的事，回到当时的记录看看。”")}</div>
        <div style={{fontSize:13,marginTop:8}}>{t("“有没有当时还无法判断的预期？能对照原稿吗？”")}</div>
        <div style={{fontSize:13,marginTop:8}}>{t("“哪一次你改过判断？后来多了什么线索？”")}</div>
        <div style={{fontSize:13,marginTop:8}}>{t("“你当时留下的问题，后来怎么答的？还有哪些没有答复？”")}</div>
        <div style={{fontSize:13,marginTop:8}}>{t("“上次的回答还算数吗？哪一次改过，为什么？”")}</div>
        <div style={{fontSize:13,marginTop:8}}>{t("“经历工具有哪些操作？只看用法，不翻旧记录。”")}</div>
        <div style={{fontSize:13,marginTop:8}}>{t("“从最初那个问题到现在，你是怎么一路问下来的？”")}</div>
        <div style={{fontSize:13,marginTop:8}}>{t("“你还在哪件事上用过这份原稿？当时是怎么想的？”")}</div>
        <div style={{fontSize:13,marginTop:8}}>{t("“恢复备份后，批量核验关联的原稿。只给统计，不展示原文。”")}</div>
      </details>
      <p style={{...style.muted,margin:'11px 0 0'}}>{t("这里只显示保存时的回执，重启后清空。标题、正文和原稿留在私聊里。")}</p>
    </>
  }

  function feedbackHint(status) {
    if(!['suspended','conflict','expired','exhausted'].includes(status))return null
    return <div style={{...style.muted,marginTop:10}}>{t("改变想法时可以明确说“以后工作时，改为先列计划”。新版本会重新试用。")}</div>
  }

  const receiptText={not_recorded:t("本轮未新增经历或心情样本。"),waiting:t("这轮正在等待完成回执。"),plain:t("本轮已记录活动，模型没有自评。"),rated:t("本轮已记录活动和自评。"),skip:t("本轮未重复记录。"),busy:t("本轮记录繁忙，已跳过。"),mismatch:t("本轮未完整结束或回复有变动，未采样。"),timeout:t("等待本轮完成回执超时，未采样。"),unavailable:t("本轮记录服务暂不可用。")}
  return function Content({d,tab,setTab,setRefresh,close,change,failed,disabled}){
    return <div lang={locales[lang]} style={style.root} data-persona="0.1.1">
      <div style={style.row}>
        <div style={{...style.row,gap:9}}><span style={{color:shades[0]}}><Icon name="heart" size={22}/></span>
          <b style={{fontSize:17}}>{t("心情面板")}</b><span style={{...style.muted,fontSize:11}}>{t("来路")}</span></div>
        <div style={style.row}>
          <select value={d.language_mode||'auto'} title={t("界面和工具语言")} aria-label={t("界面和工具语言")}
            disabled={disabled} onChange={e=>change(e.target.value)}
            style={{fontSize:12,fontFamily:'inherit',padding:'3px 4px',maxWidth:88,color:'inherit',background:'transparent',borderRadius:6,border:'1px solid color-mix(in srgb,currentColor 22%,transparent)'}}>
            <option value="auto">{t("自动")}</option>
            <option value="zh">中文</option>
            <option value="en">English</option>
            <option value="ja">日本語</option>
          </select>
          <button type="button" title={t("刷新")} aria-label={t("刷新心情")} style={style.button} onClick={()=>setRefresh(x=>x+1)}><Icon name="refresh"/></button>
          <button type="button" title={t("关闭")} aria-label={t("关闭面板")} style={style.button} onClick={close}><Icon name="close"/></button>
        </div>
      </div>
      <div style={{display:'flex',borderBottom:'1px solid color-mix(in srgb,currentColor 12%,transparent)',margin:'10px 0 14px'}}>
        {[t("此刻"),t("轨迹"),t("成长"),t("回望")].map((text,i)=><button type="button" key={text} aria-pressed={i===tab} onClick={()=>setTab(i)} style={{...style.button,flex:1,fontSize:14,padding:'7px 0',borderBottom:'2px solid '+(i===tab?shades[0]:'transparent'),borderRadius:0,fontWeight:tab===i?650:400,opacity:i===tab?1:.7}}>{text}</button>)}
      </div>
      {failed&&<p role="alert">{t("切换失败，请重试。")}</p>}
      {tips[d.status]&&<p role="status" style={{...style.muted,margin:'0 0 10px'}}>{tips[d.status]}</p>}
      {tab===0&&receiptText[d.receipt]&&<p style={{...style.muted,margin:'0 0 8px'}}>{receiptText[d.receipt]}</p>}
      {tab===0?<Now data={d}/>:tab===1?<History data={d}/>:tab===2?<Growth data={d}/>:<LookingBack data={d}/>}
      <div style={{...style.row,...style.muted,marginTop:15,fontSize:11.5}}><span>{t("AI 表达状态 · 仅当前会话")}</span><span>{d.version?'v'+d.version:t("本地只读")}</span></div>
    </div>
  }
}
const views=Object.fromEntries(Object.keys(locales).map(lang=>[lang,makeView(lang)]))

function Sheet({session,gate,busy,close,onLanguage}) {
  const [data,setData]=useState({status:'loading'})
  const [tab,setTab]=useState(0)
  const [refresh,setRefresh]=useState(0)
  const [saving,setSaving]=useState(false)
  const [failed,setFailed]=useState(false)
  useEffect(()=>{
    if(gate||saving) return
    let disposed=false,timer
    const load=async()=>{
      let value
      try {
        value=await host.request('plugin.behavior_layer.panel',session?{session_id:session}:{},4000)
        if(!value||!['ready','draft','empty','off','unavailable'].includes(value.status)) throw Error()
      } catch {value={status:'unavailable'}}
      if(disposed)return
      setData(value)
      timer=setTimeout(load,session?3500:12000)
    }
    load()
    return ()=>{disposed=true;clearTimeout(timer)}
  },[session,gate,refresh,busy,saving])
  const d=gate?{status:gate}:data

  const lang=Object.hasOwn(locales,d.language)?d.language:fallback
  useEffect(()=>{onLanguage(lang)},[lang,onLanguage])
  async function change(mode) {
    if(!session||gate||saving)return
    setFailed(false)
    setSaving(true)
    try{
      const r=await host.request('plugin.behavior_layer.language',{session_id:session,mode},4000)
      if(r?.language_mode!==mode||!Object.hasOwn(locales,r.language))throw Error()
      setData(previous=>({...previous,language:r.language,language_mode:r.language_mode}))
    }catch{setFailed(true)}
    finally{setSaving(false)}
  }
  const View=views[lang]
  return <View {...{d,tab,setTab,setRefresh,close,change,failed}} disabled={!session||!!gate||saving||!d.language_mode}/>
}

function Heart(){
  const [open,setOpen]=useState(false)
  const s=host.state
  const session=useValue(s.focusedSessionId), owner=useValue(s.focusedSessionOwner)
  const connection=useValue(s.connectionId), profile=useValue(s.gatewayProfile)
  const gateway=useValue(s.gateway), busy=useValue(s.busy)
  const gate=gateway!=='open'?'offline':
    profile!=='default'||(session&&(!owner||owner.profile!==profile||owner.connectionId!==connection))?'other':''
  const [lang,onLanguage]=useState(fallback)
  const t=translator(lang)
  return <Popover open={open} onOpenChange={setOpen}>
    <PopoverTrigger asChild>
      <button title={t("心情面板 · 来路")} aria-label={t("心情面板")} type="button"
        style={{...style.button,WebkitAppRegion:'no-drag',pointerEvents:'auto',whiteSpace:'nowrap',height:'100%',minHeight:22,fontSize:13,gap:5,padding:'0 6px',background:open?'color-mix(in srgb,#459689 16%,transparent)':'transparent'}}>
        <Icon name="heart" size={16}/>{t("心情")}
      </button>
    </PopoverTrigger>
    <PopoverContent align="end" sticky="always" collisionPadding={10}
      side="top" sideOffset={10} aria-label={t("来路心情面板")} style={{width:'min(374px, calc(100vw - 24px))',maxHeight:'min(630px, calc(100vh - 68px))',overflowY:'auto',padding:'16px 18px',borderRadius:17,WebkitAppRegion:'no-drag',boxShadow:'0 12px 42px #0002'}}>
      {open&&<Sheet onLanguage={onLanguage} key={JSON.stringify([connection,profile,session,owner,gate])} session={session} gate={gate} busy={busy} close={()=>setOpen(false)}/>}
    </PopoverContent>
  </Popover>
}


const t=translator(fallback)
export default {
  id:'behavior_layer',name:t("来路 · 心情面板"),description:t("在状态栏查看当前会话的心情、活动意愿、探索与成长记录。"),
  register(ctx){ctx.register({id:'mood',area:'statusBar.right',order:30,render:()=> <Heart/>})}
}
