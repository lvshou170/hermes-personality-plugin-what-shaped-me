import React,{useState,useEffect,useRef} from 'react'
import {host,useValue,Popover,PopoverTrigger,PopoverContent} from '@hermes/plugin-sdk'

const shades=['#429489','#CF8852','#6895BA','#B79460','#BD7889']
const axes={curiosity:'好奇',enjoyment:'享受',groundedness:'踏实',concern:'担忧',frustration:'受挫'}
const modes={conversation:'交谈',technical_work:'工作',exploration:'探索',creative_work:'创作'}
const actions={notes:'手记',studio:'创作',stance:'立场',read:'探索阅读',choice:'偏好选择',proposal:'成长提议',journal:'兴趣与判断'}
const journalState={pending:'等本轮回复完成后保存。',saved:'最近一条记录已保存。',conflict:'旧版本已经变化，本轮没有覆盖它。',duplicate:'已有同一条记录。',skipped:'本轮未保存，旧记录保留。',unavailable:'这次记录未能写入。'}
const tone={brighter:'轻快',steady:'平稳',heavier:'沉重'}
const tips={draft:'选中一段本地对话后，心情会随会话切换。',empty:'这里还没有已完成的记录。',off:'当前配置已关闭心情记录。',loading:'正在读取本地状态…',unavailable:'暂时读不到这个会话的状态。',other:'心情面板只读取本机默认配置。',offline:'网关尚未连接，等待恢复。'}
const style = {
  root:{fontSize:14,lineHeight:1.5,textAlign:'left',color:'inherit',fontFamily:'inherit',fontVariantNumeric:'tabular-nums'},
  muted:{color:'inherit',opacity:.71,fontSize:12.5},
  row:{display:'flex',alignItems:'center',justifyContent:'space-between',gap:8},
  button:{cursor:'pointer',background:'transparent',border:0,color:'inherit',fontFamily:'inherit',display:'flex',alignItems:'center',justifyContent:'center',padding:'5px',borderRadius:7},
  card:{padding:'13px 14px',borderRadius:13,background:'color-mix(in srgb,currentColor 5%,transparent)'},
  line:{borderBottom:'1px solid color-mix(in srgb,currentColor 10%,transparent)',padding:'10px 1px'}
}

function Icon({name,size=17}) {
  const glyphs={heart:'M3 11C-1 4 7 1 12 7C17 1 25 4 21 11C19 15 16 18 12 21C8 18 5 15 3 11ZM3 12H8L10 9L13 15L15 12H21',refresh:'M20 11a8 8 0 1 0-2 6M20 4v7h-7',close:'M6 6l12 12M6 18L18 6'}
  return <svg aria-hidden="true" viewBox="0 0 24 24" width={size} height={size} fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"><path d={glyphs[name]}/></svg>
}

function Pulse({value}) {
  const active=typeof value==='number'
  return <div style={{position:'relative',width:86,height:86,flexShrink:0}}>
    <svg width="86" height="86" viewBox="0 0 86 86" aria-hidden="true">
      <circle cx="43" cy="43" r="36" stroke="currentColor" opacity=".1" strokeWidth="6" fill="none"/>
      {active&&<circle cx="43" cy="43" r="36" transform="rotate(-90 43 43)" stroke={value>=50?shades[0]:shades[4]} strokeLinecap="round" strokeWidth="6" strokeDasharray={value*2.262+' 227'} fill="none"/>}
    </svg>
    <div style={{position:'absolute',inset:0,display:'grid',placeContent:'center',textAlign:'center'}}>
      <b style={{fontSize:22,lineHeight:1.2}}>{active?value:'—'}</b>
      <span style={{...style.muted,fontSize:11}}>愉悦度</span>
    </div>
  </div>
}

function Meter({name,n,color}) {
  return <div style={{display:'grid',gridTemplateColumns:'40px 1fr 36px',alignItems:'center',gap:12,marginTop:10}}>
    <span>{name}</span>
    <div style={{borderRadius:6,overflow:'hidden',height:6,background:'color-mix(in srgb,currentColor 9%,transparent)'}}>
      <div style={{height:6,borderRadius:6,width:(n??0)+'%',background:color}}/>
    </div>
    <span style={{...style.muted,textAlign:'right'}}>{n==null?'—':n+'%'}</span>
  </div>
}

function Now({data:d}) {
  const a=d.activity, v=d.willingness?.[a]
  const leading=Object.keys(axes).filter(k=>d.emotions?.[k]>0).sort((x,y)=>d.emotions[y]-d.emotions[x])
  const top=leading.slice(0,2).filter((k,i)=>i===0||d.emotions[k]>=8).map(k=>axes[k]).join(' · ')
  return <>
    <div style={{...style.row,...style.card,justifyContent:'flex-start',gap:18,background:'color-mix(in srgb,#459689 10%,transparent)'}}>
      <Pulse value={d.happiness}/>
      <div>
        <div style={style.muted}>{modes[a]||'当前会话'}</div>
        <div style={{fontSize:19,fontWeight:600,margin:'2px 0'}}>{top|| (d.happiness!=null?'平稳':'暂无自评')}</div>
        <div style={style.muted}>{v==null?'活动意愿未记录':modes[a]+'意愿  '+v+'%'}</div>
      </div>
    </div>
    <div style={{padding:'5px 3px 15px'}}>
      {Object.keys(axes).map((k,i)=><Meter key={k} name={axes[k]} n={d.emotions?.[k]} color={shades[i]}/>)}
    </div>
    <div style={{...style.row,...style.card}}>
      {['engagement_delta','caution_delta'].map((k,i)=><div key={k} style={{flex:1}}>
        <div style={style.muted}>{i?'检查带来的谨慎变化':'检查带来的投入变化'}</div>
        <b style={{fontSize:17}}>{typeof d.checks?.[k]==='number'?'+'+d.checks[k].toFixed(3):'—'}</b>
      </div>)}
    </div>
    <p style={{...style.muted,margin:'10px 2px 0'}}>自评随时间淡化。检查只影响表达，不改变执行权限。</p>
  </>
}

function History({data:d}) {
  const rows=d.history||[]
  const points=rows.filter(v=>v.happiness!=null)
  return <>
    <div style={{...style.row,marginBottom:8}}><b>近期变化</b><span style={style.muted}>{rows.length} 次记录</span></div>
    {points.length>1&&<svg aria-label="愉悦度记录" viewBox="0 0 300 70" style={{width:'100%',display:'block',background:'color-mix(in srgb,#459689 8%,transparent)',borderRadius:10}}>
      <path d="M6 35H294" stroke="currentColor" strokeOpacity=".20" strokeDasharray="4 5"/>
      <polyline stroke={shades[0]} strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" fill="none" points={points.map((v,i)=>(8+284*i/(points.length-1))+','+(35-(v.happiness-50)*2.4)).join(' ')}/>
    </svg>}
    {!rows.length&&<div style={style.card}>还没有可显示的轨迹</div>}
    {rows.slice().reverse().map((v,i)=><div key={i} style={{...style.row,...style.line}}>
      <div><div>{[modes[v.activity],axes[v.axis],axes[v.secondary],tone[v.tone]].filter(Boolean).join(' · ')}</div>
        <div style={style.muted}>{new Date(v.time*1000).toLocaleString('zh-CN',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})}　{v.actions.map(k=>actions[k]).join(' / ')}</div></div>
      <b>{v.happiness??'—'}</b>
    </div>)}
  </>
}

const practiceLabels={waiting:'积累经历',trial:'试用中',kept:'决定保留',review:'等待回看',reconsider:'有反例，已停止提示',expired:'试用已结束',paused:'已暂停',withdrawn:'已撤回'}
const preferenceLabels={pending:'等待本轮完成',trial:'已开始试用',adopted:'已采纳',suspended:'已暂停',counter:'已记下反对意见',skipped:'未保存',unavailable:'暂时无法确认',held:'暂缓试用',expired:'试用到期',exhausted:'已用完试用次数',conflict:'与已有偏好不同，未覆盖',candidate:'等待更多依据',retired:'已撤回'}

function RecentGrowth({data:d}) {
  const m=d.practice_status
  const phase=practiceLabels[m?.phase]
  const feedback=preferenceLabels[d.preference_status]
  if(!phase&&!feedback)return null
  const quiet=['withdrawn','reconsider','paused','expired'].includes(m?.phase)
  return <section aria-label="本次会话的成长回执" style={{...style.card,marginBottom:10,background:'color-mix(in srgb,#459689 9%,transparent)'}}>
    <div style={{...style.row,marginBottom:8}}><b>最近的变化</b><span style={style.muted}>本次会话</span></div>
    {phase&&<>
      <div style={style.row}><span style={style.muted}>它尝试的方法</span><b style={{fontSize:13}}>{phase}</b></div>
      <div style={{display:'grid',gridTemplateColumns:'repeat(3,1fr)',margin:'11px 0 8px',gap:6}}>
        {[[m.independent_sessions,'独立会话'],[m.offers,'收到提示'],[m.acted_after_offer,'随后尝试']].map(([n,label])=>
          <div key={label} style={{display:'grid',textAlign:'center',gap:1,borderRadius:9,background:'color-mix(in srgb,currentColor 4%,transparent)',padding:'7px 0'}}>
            <b style={{fontSize:18,fontWeight:600}}>{Number.isInteger(n)?n:'—'}</b><span style={{...style.muted,fontSize:11.5}}>{label}</span>
          </div>)}
      </div>
      <div style={style.muted}>{quiet?'旧经历仍可回看，这个方法不再主动提示。':'提示后的行动单独统计，不算新的独立支持。'}</div>
    </>}
    {feedback&&<div style={{...style.row,marginTop:phase?11:0}}><span style={style.muted}>你的长期反馈</span><b style={{fontSize:13}}>{feedback}</b></div>}
  </section>
}

function Growth({data:d}) {
  const flags=d.switches||{}
  return <>
    <RecentGrowth data={d}/>
    <div style={style.card}>
      <div style={{...style.row,marginBottom:5}}><b>本次会话</b><span style={style.muted}>{d.samples||0} 轮 · {d.reports||0} 次自评</span></div>
      <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:'6px 18px'}}>
        {Object.entries(actions).map(([k,v])=><div key={k} style={style.row}><span style={style.muted}>{v}</span><b>{d.actions?.[k]??'—'}</b></div>)}
      </div>
    </div>
    <div style={{...style.card,marginTop:10}}>
      <div style={style.row}><b>兴趣与自我判断</b><span style={style.muted}>{d.journal==null?'—':d.journal?'已启用':'未开启'}</span></div>
      <div style={{...style.muted,marginTop:5}}>{journalState[d.journal_status]||'想回看时，可以请它翻一翻以前的选择。'}</div>
    </div>
    <div style={{marginTop:10}}>
      {[['手记与原文批注',flags.notes],['工作室与草稿',flags.studio],['选择、修订与撤回',flags.stance],['长期偏好',d.growth],['本地探索素材',d.materials>0]].map(([label,on],i)=>
        <div key={label} style={{...style.row,...style.line}}><span>{label}</span><span style={style.muted}>{on==null||i===4&&d.materials==null?'—':on?(i===4?d.materials+' 篇':'已启用'):'未开启'}</span></div>)}
    </div>
    {feedbackHint(d.preference_status)}
    <div style={{...style.muted,marginTop:10}}>工具按轮次计数。这里不展示私密标题、原稿或判断正文。</div>
  </>
}

const decisionLabels={returned_text:'又写下了原来的选择',repeated_text:'再次写下相同的选择',changed_text:'这次的选择有变化',single_text:'写下了一次选择'}
const outcomeLabels={met:'符合预期',partial:'部分符合',missed:'与预期不同',unknown:'还无法判断'}
const entryLabels={start:'开始记录',revisit:'回看',revise:'修订',pause:'暂停',resume:'继续',withdraw:'撤回',reassess:'补充自评',respond:'回应问题',amend_answer:'更正回答'}

function LookingBack({data:d}){
  if(!d.journal)return <p style={style.muted}>{d.journal===false?'兴趣与自我判断已关闭。':'请先选中可用的本机私聊。'}</p>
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
    &&(receipt.resolution==='answered'?(amended?'已更新回答':'已写下回答'):receipt.resolution==='set_aside'?'决定不再追问':amended&&receipt.resolution==='uncertain'?'改为暂不确定':null)
  const timed=receipt?.operation==='pause'&&Number.isInteger(receipt.days)&&receipt.days>=1&&receipt.days<=90
  const labels=repeat?['较早的选择','中途改选','再次选择']:points.length===1?['这次']:['此前','这次']
  return <>
    <div style={{...style.row,marginBottom:10}}><b>本次会话的最近一笔</b>
      {op&&<span style={style.muted}>{op} · 第 {receipt.revision} 版</span>}
    </div>
    {!op?<div style={style.card}>本次连接还没有可展示的记录。
      <div style={{...style.muted,marginTop:7}}>可以翻阅之前的经历，也可以暂时不记下任何事。</div>
    </div>:<>
      {decision&&points.length>0&&<section aria-label="选择的版本变化" style={{...style.card,background:'color-mix(in srgb,#429489 9%,transparent)'}}>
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
        <div style={style.muted}>{repeat?'前后用词相同。两次选择的理由可能不同。':'数字是记录的版本号，只比较明确写下的选择。'}</div>
      </section>}
      {outcome&&<div style={{...style.card,marginTop:9}}>
        <div style={style.row}><span style={style.muted}>回看第 {receipt.review_of} 版的预期</span><b>{outcome}</b></div>
        {previous&&<div style={{...style.row,...style.line}}><span style={style.muted}>第 {receipt.previous_assessment} 版自评已保留</span><span>{previous}</span></div>}
        <div style={{...style.muted,marginTop:5}}>这是它事后的自评。若两次记录都关联了同一份原稿，可以在私聊里问“前后两版改了什么？”</div>
      </div>}
      {receipt.expected&&<div style={{...style.row,...style.line}}><span>留下新的预期</span><span style={style.muted}>待回看</span></div>}
      {response&&<div style={{...style.row,...style.line}}><span>第 {receipt.question_of} 版的问题</span><b>{response}</b></div>}
      {amended&&response&&<div style={{...style.muted,marginTop:5}}>第 {receipt.previous_response} 版的回答仍保留，可在私聊中核对更正依据。</div>}
      {receipt.asked===true&&<div style={{...style.row,...style.line}}><span>留下新的问题</span><span style={style.muted}>可在私聊中回看</span></div>}
      {timed?<section style={style.card} aria-label="话题暂放回执">
        <b>暂放 {receipt.days} 天</b>
        <div style={{...style.muted,marginTop:7}}>到时可以在私聊里问“哪些话题到时间了？” 话题仍会暂停，不会自动提醒或恢复。</div>
      </section>:!decision&&!outcome&&!receipt.expected&&!response&&receipt.asked!==true&&<div style={style.card}>已保存本次{op}。可以在私聊中查看对应的经历。</div>}
    </>}
    <details style={{...style.card,marginTop:12}}>
      <summary style={{cursor:'pointer',fontWeight:600}}>可以怎样问它</summary>
      <div style={{fontSize:13,marginTop:9}}>“你当初为什么这么选？后来哪一次改变了想法？”</div>
      <div style={{fontSize:13,marginTop:8}}>“找一件你预料错的事，回到当时的记录看看。”</div>
      <div style={{fontSize:13,marginTop:8}}>“有没有当时还无法判断的预期？能对照原稿吗？”</div>
      <div style={{fontSize:13,marginTop:8}}>“哪一次你改过判断？后来多了什么线索？”</div>
      <div style={{fontSize:13,marginTop:8}}>“你当时留下的问题，后来怎么答的？还有哪些没有答复？”</div>
      <div style={{fontSize:13,marginTop:8}}>“上次的回答还算数吗？哪一次改过，为什么？”</div>
      <div style={{fontSize:13,marginTop:8}}>“经历工具有哪些操作？只看用法，不翻旧记录。”</div>
      <div style={{fontSize:13,marginTop:8}}>“从最初那个问题到现在，你是怎么一路问下来的？”</div>
      <div style={{fontSize:13,marginTop:8}}>“你还在哪件事上用过这份原稿？当时是怎么想的？”</div>
      <div style={{fontSize:13,marginTop:8}}>“恢复备份后，批量核验关联的原稿。只给统计，不展示原文。”</div>
    </details>
    <p style={{...style.muted,margin:'11px 0 0'}}>这里只显示保存时的回执，重启后清空。标题、正文和原稿留在私聊里。</p>
  </>
}

function feedbackHint(status) {
  if(!['suspended','conflict','expired','exhausted'].includes(status))return null
  return <div style={{...style.muted,marginTop:10}}>改变想法时可以明确说“以后工作时，改为先列计划”。新版本会重新试用。</div>
}

const receiptText={not_recorded:'本轮未新增经历或心情样本。',waiting:'这轮正在等待完成回执。',plain:'本轮已记录活动，模型没有自评。',rated:'本轮已记录活动和自评。',skip:'本轮未重复记录。',busy:'本轮记录繁忙，已跳过。',mismatch:'本轮未完整结束或回复有变动，未采样。',timeout:'等待本轮完成回执超时，未采样。',unavailable:'本轮记录服务暂不可用。'}
function Sheet({session,gate,busy,close}) {
  const [data,setData]=useState({status:'loading'})
  const [tab,setTab]=useState(0)
  const [refresh,setRefresh]=useState(0)
  useEffect(()=>{
    if(gate) return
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
  },[session,gate,refresh,busy])
  const d=gate?{status:gate}:data
  return <div style={style.root} data-persona="0.1.0">
    <div style={style.row}>
      <div style={{...style.row,gap:9}}><span style={{color:shades[0]}}><Icon name="heart" size={22}/></span>
        <b style={{fontSize:17}}>心情面板</b><span style={style.muted}>来路</span></div>
      <div style={style.row}>
        <button type="button" title="刷新" aria-label="刷新心情" style={style.button} onClick={()=>setRefresh(x=>x+1)}><Icon name="refresh"/></button>
        <button type="button" title="关闭" aria-label="关闭面板" style={style.button} onClick={close}><Icon name="close"/></button>
      </div>
    </div>
    <div style={{display:'flex',borderBottom:'1px solid color-mix(in srgb,currentColor 12%,transparent)',margin:'10px 0 14px'}}>
      {['此刻','轨迹','成长','回望'].map((text,i)=><button type="button" key={text} aria-pressed={i===tab} onClick={()=>setTab(i)} style={{...style.button,flex:1,fontSize:14,padding:'7px 0',borderBottom:'2px solid '+(i===tab?shades[0]:'transparent'),borderRadius:0,fontWeight:tab===i?650:400,opacity:i===tab?1:.7}}>{text}</button>)}
    </div>
    {tips[d.status]&&<p role="status" style={{...style.muted,margin:'0 0 10px'}}>{tips[d.status]}</p>}
    {tab===0&&receiptText[d.receipt]&&<p style={{...style.muted,margin:'0 0 8px'}}>{receiptText[d.receipt]}</p>}
    {tab===0?<Now data={d}/>:tab===1?<History data={d}/>:tab===2?<Growth data={d}/>:<LookingBack data={d}/>}
    <div style={{...style.row,...style.muted,marginTop:15,fontSize:11.5}}><span>AI 表达状态 · 仅当前会话</span><span>{d.version?'v'+d.version:'本地只读'}</span></div>
  </div>
}

function Heart(){
  const [open,setOpen]=useState(false)
  const s=host.state
  const session=useValue(s.focusedSessionId), owner=useValue(s.focusedSessionOwner)
  const connection=useValue(s.connectionId), profile=useValue(s.gatewayProfile)
  const gateway=useValue(s.gateway), busy=useValue(s.busy)
  const gate=gateway!=='open'?'offline':
    profile!=='default'||(session&&(!owner||owner.profile!==profile||owner.connectionId!==connection))?'other':''
  return <Popover open={open} onOpenChange={setOpen}>
    <PopoverTrigger asChild>
      <button title="心情面板 · 来路" aria-label="心情面板" type="button"
        style={{...style.button,WebkitAppRegion:'no-drag',pointerEvents:'auto',whiteSpace:'nowrap',height:'100%',minHeight:22,fontSize:13,gap:5,padding:'0 6px',background:open?'color-mix(in srgb,#459689 16%,transparent)':'transparent'}}>
        <Icon name="heart" size={16}/>心情
      </button>
    </PopoverTrigger>
    <PopoverContent align="end" sticky="always" collisionPadding={10}
      side="top" sideOffset={10} aria-label="来路心情面板" style={{width:'min(374px, calc(100vw - 24px))',maxHeight:'min(630px, calc(100vh - 68px))',overflowY:'auto',padding:'16px 18px',borderRadius:17,WebkitAppRegion:'no-drag',boxShadow:'0 12px 42px #0002'}}>
      {open&&<Sheet key={JSON.stringify([connection,profile,session,owner,gate])} session={session} gate={gate} busy={busy} close={()=>setOpen(false)}/>}
    </PopoverContent>
  </Popover>
}

export default {
  id:'behavior_layer',name:'来路 · 心情面板',description:'在状态栏查看当前会话的心情、活动意愿、探索与成长记录。',
  register(ctx){ctx.register({id:'mood',area:'statusBar.right',order:30,render:()=> <Heart/>})}
}
