"""Localized static help and explanations. Never rewrite journal prose or source bodies."""
from . import journal_help

# Each row pairs a title and usage note in English and Japanese.
HELP = {
"help": ("Browse operations", "Omit about for all groups. For a format check, set about to another operation and check_fields=true. Use fictitious values. No access or state checks run.",
         "操作案内", "about を省くと一覧が出ます。別の操作を about に指定し、check_fields=true と架空の値を渡すと書式だけを確認できます。権限や状態は確認しません。"),
"list": ("List topics", "Active topics by default. Only titles and metadata are shown. Use next_offset as offset.",
         "話題の一覧", "通常は進行中の話題の題名と情報を返します。続きは next_offset を offset に渡します。"),
"next": ("Find a topic to revisit", "Returns up to three candidates. Use focus=due on request. A due topic stays paused until resumed. Listing adds no evidence.",
         "次に振り返る話題", "候補は最大3件。依頼があれば focus=due で期限を確認します。再開は明示的に行います。一覧だけでは根拠は増えません。"),
"recall": ("Find the original words", "Use one to six terms. All must occur in one revision. Page with next_before and check matched_revision using trace.",
           "言葉で探す", "1〜6個の語を同じ版の中で検索します。next_before で続きをたどり、matched_revision を trace で確認します。"),
"read": ("Read a topic", "Take id from list or next. Newest first. Page with offset=next_offset. Check revision before writing. An eligible session counts once per period. See practice_evidence.why.",
         "話題を読む", "list や next で得た id を使います。新しい順に、続きは offset=next_offset で表示。書く前に revision を確認します。各期間の同一セッションは1回だけ数えます。理由は practice_evidence.why にあります。"),
"trace": ("Trace an earlier judgment", "Set entry_revision for an earlier point in time. Only some milestones are shown. Counts use available prompt receipts. Identical choices may have different reasons.",
          "判断をたどる", "過去の時点を entry_revision で指定します。節目は一部のみで、集計には現存する提案記録を使います。同じ選択でも理由は異なり得ます。"),
"patterns": ("Recent activity and reading receipts", "Activity alone cannot establish intent. Reopen an exact edition with persona_experience read, id and edition_sha256.",
             "最近の活動と読書記録", "活動だけでは意図を断定できません。元の版を読むには persona_experience read に id と edition_sha256 を渡します。"),
"start": ("Start a topic", "Choose a title. Record a testable expectation if useful. Only method accepts practice. One action is insufficient to establish a preference.",
          "話題を始める", "題名を決め、必要なら確かめられる予想を残します。practice は method 専用です。1回の行動から好みを断定しません。"),
"revisit": ("Revisit or assess an expectation", "Supply thought unless effect=open. For a first assessment include review_of, outcome and thought. A trial requires support in two independent sessions. Only later support can justify keep=true. mixed or challenges stops cues.",
           "振り返りと最初の評価", "effect=open 以外では thought が必要です。初回評価には review_of、outcome、thought を渡します。試用には独立した2セッションの裏付けが必要です。その後さらに支持すれば keep=true が使えます。mixed と challenges は提案を止めます。"),
"revise": ("Revise a judgment", "Starts a new evidence period and keeps earlier revisions. Only method accepts practice. For a first assessment include review_of, outcome and thought.",
           "判断を改める", "新しい集計期間を始め、以前の版も残します。practice は method 専用です。初回評価には review_of、outcome、thought を付けます。"),
"pause": ("Pause a topic", "Omit days to pause indefinitely, or specify 1 to 90 days. review_after is a Unix timestamp. No scheduled reminders or automatic resume.",
          "話題を保留にする", "days は1〜90日、省略時は無期限です。review_after は Unix 時刻です。自動通知や自動再開はありません。"),
"resume": ("Resume a paused topic", "Only paused topics can resume. Viewing a list never resumes them. If viewing only, wait until the next turn and check the revision.",
           "保留を解除する", "保留中の話題を明示的に再開します。閲覧だけでは再開しません。閲覧専用のときは次のターンで版を確認します。"),
"withdraw": ("Withdraw a topic", "Retains history. Withdrawal is final. Use pause for temporary breaks.",
             "話題を撤回する", "履歴は残ります。撤回は取り消せません。一時的に止める場合は pause を使います。"),
"reviews": ("Find past assessments", "Latest assessments by default. Use first or updated to filter. Use next with focus=expectations for unassessed items. Confirm with trace.",
            "評価を探す", "通常は最新の評価を表示します。first、updated で絞り込み、未評価は next の focus=expectations で探します。trace で確認できます。"),
"reassess": ("Append a new assessment", "review_of identifies the original expectation. Take previous_assessment from reviews. Require review_of < previous_assessment <= base_revision. Earlier assessments remain.",
             "再評価を追加する", "元の予想を review_of に、reviews の直近の評価を previous_assessment に指定します。review_of < previous_assessment <= base_revision を守ります。以前の評価も残ります。"),
"questions": ("Find questions and responses", "With id, search one period. Without id, search active topics and omit unrecorded. Missing responses differ from explicit uncertainty.",
              "問いと回答を探す", "id があれば指定した期間を調べます。なければ進行中の話題から探し、unrecorded は使えません。未回答と不確かという回答は区別されます。"),
"thread": ("Follow a chain of questions", "Get question_of from questions. Up to four pairs per page. Use detail=summary for counts across the whole thread. Co-occurrence cannot establish cause.",
           "一連の問いをたどる", "questions から question_of を取得します。1ページ最大4組。detail=summary は全体の件数だけを示します。同時に記録されても因果関係は断定できません。"),
"respond": ("Respond or set a question aside", "One initial response per question in the current period. question_of must not exceed base_revision. A further question is optional.",
            "回答する、または問いを保留にする", "現在の期間で各問の初回回答は1回です。question_of は base_revision 以下にします。次の問いも任意で残せます。"),
"answer_history": ("Review answer corrections", "Newest first. Limit by entry_revision and use source to verify the response_revision when permitted.",
                   "回答の訂正履歴", "新しい順に表示します。entry_revision で時点を絞り、権限があれば response_revision を source で確認します。"),
"amend_answer": ("Correct an answer", "Use latest_response_revision from answer_history as previous_response. Require question_of < previous_response <= base_revision. The original remains.",
                 "回答を訂正する", "answer_history の latest_response_revision を previous_response に指定します。question_of < previous_response <= base_revision を守ります。元の回答も残ります。"),
"sources": ("List sources from this turn", "Use a source_ref from a permitted action in this turn. Replaying an old write does not issue a new receipt.",
            "このターンの出典", "今回の許可された操作で得た source_ref を使います。過去の書き込みの再送では新しい記録は発行されません。"),
"source": ("Verify a linked edition", "Use the linked entry_revision. check_only=true returns the integrity result without the body.",
           "引用した版を確認する", "引用した版の entry_revision を指定します。check_only=true では本文を表示せず照合結果を返します。"),
"audit": ("Check a set of sources", "Use detail=summary for counts only. Results cover the current page. Keep filters unchanged for the next page.",
          "出典を一括で照合する", "detail=summary はこのページの集計だけを返します。次のページでも条件を変えずに使います。"),
"related": ("Find shared sources", "Choose either a linked revision or a current source_ref. Default is same_source. A shared citation does not establish support or causation.",
            "同じ出典を探す", "引用した版または今回の source_ref の一方だけを指定します。既定は same_source。共通の出典だけでは賛同や因果関係はわかりません。"),
"compare": ("Compare two editions", "Specify from_revision unless comparing an assessment and its expectation. Use diff_mode=lines to skip unchanged lines and diff_page=next_page to continue.",
            "二つの版を比べる", "予想と評価の組を除き from_revision で前の版を指定します。diff_mode=lines で変更行を表示し、diff_page=next_page で次に進みます。"),
}

GROUPS = {
    "找旧记录": ("Browse the journal", "過去の記録"),
    "写下或暂放": ("Write or pause", "記入と保留"),
    "预期与自评": ("Expectations and reviews", "予想と自己評価"),
    "问题与回应": ("Questions and answers", "問いと回答"),
    "核对出处": ("Verify sources", "出典の確認"),
    "使用说明": ("Help", "使い方"),
}
SAMPLES = {
    "潮汐": ("tide","潮の満ち引き"), "潮汐与月相": ("Tides and moon phases","潮と月の満ち欠け"),
    "复核记录": ("Review notes","記録を確かめる"), "哪一处还没核对？": ("What is still unchecked?","まだ確認していない点は？"),
    "只观察了前半段": ("I saw only the first half.","前半しか見ていない。"),
    "出现了另一种情况": ("I found an exception.","別の例が見つかった。"),
    "重新选择观察条件": ("Try different conditions.","観察条件を変える。"),
    "还缺另一组记录": ("I need one more sample.","もう一組の記録が必要だ。"),
    "两次观察结果相同": ("Both observations agree.","二度とも結果は同じだった。"),
    "暂时缺少条件": ("The conditions are missing.","まだ条件がそろわない。"),
    "换一天后结果不同": ("The result changed the next day.","翌日は結果が変わった。"),
}
ISSUES = {
    "type": ("Check the field type.", "型を確認してください。"),
    "range": ("Choose an integer within the stated range.","範囲内の整数を指定してください。"),
    "missing": ("This field is required.","この項目が必要です。"),
    "duplicate": ("Remove duplicate IDs.","重複したIDを除いてください。"),
    "choice": ("Choose a listed value.","選択肢から指定してください。"),
    "conflict": ("Use a receipt or a revision, not both.","参照コードと版のどちらか一方を使ってください。"),
    "size": ("Shorten the list.","リストを短くしてください。"),
    "requires_id": ("An id is required.","id が必要です。"),
    "unexpected": ("Remove this field.","この項目は使えません。"),
    "category": ("Only method accepts practice.","practice は method 専用です。"),
    "terms": ("Use 1 to 6 distinct search terms.","異なる検索語を1〜6個指定してください。"),
    "length": ("Shorten the text to the stated limit.","文字数の上限を確認してください。"),
    "text": ("Use nonempty text. Only tabs and newlines are allowed controls.","空の文字列は使えません。制御文字はタブと改行だけが使えます。"),
    "format": ("Check the required lowercase hexadecimal ID length.","小文字の16進数と桁数を確認してください。"),
    "condition": ("Only specify keep=true with effect=supports.","keep=true は effect=supports の場合に限ります。"),
    "order": ("Check the order of revisions against the operation rules.","操作の条件に従い版の順序を確認してください。"),
}
WHY = {
    "user_directed": ("The user directed this action. It does not count as independent.","利用者が指定した行動のため、自発的な試行には数えません。"),
    "unknown": ("The origin is uncertain. No count added.","選択の経緯が不明なため集計しません。"),
    "system_suggested": ("A system suggestion preceded the selection.","システムが候補を提示したため集計しません。"),
    "first_in_session": ("First qualifying action in this session and period.","この期間で、このセッションを初めて集計しました。"),
    "same_session": ("This session already counts for the period.","この期間ではすでに集計済みのセッションです。"),
    "prompted": ("A cue for this method was recorded at or before the action.","行動以前または同時に同じ方法の提案が記録されています。"),
    "missing_action": ("No matching action was recorded.","対応する行動の記録がありません。"),
    "check_failed": ("The check failed and was excluded.","確認に失敗したため集計しません。"),
    "mixed_checks": ("Both passing and failing checks occurred.","成功と失敗が混在しています。"),
    "counterexample": ("A counterexample calls for a review.","反例があり、見直しが必要です。"),
    "open": ("This revisit did not explicitly support the method.","今回の振り返りには明確な支持がありません。"),
}


def guide(data, lang, *, sdk=False):
    if lang=="zh":
        return data
    i = int(lang=="ja")
    if "valid" in data:
        data["note"]=("Syntax only. No execution or access check.","書式のみ確認しました。実行や権限の確認は行っていません。")[i]
        for issue in data.get("issues",[]):
            issue["hint"]=ISSUES.get(issue["code"], ("Check the operation fields.","操作の項目を確認してください。"))[i]
        return data
    data["note"]=("Static help. Examples are fictional. Use IDs from permitted results.",
                  "静的な操作案内です。例は架空です。許可された結果のIDを使ってください。")[i]
    if "groups" in data:
        data["groups"]={GROUPS[name][i]: {op:HELP[op][2*i] for op in ops}
                        for name,ops in journal_help.GROUPS.items()}
        return data
    op=data["operation"]
    title,rules=HELP[op][2*i:2*i+2]
    if sdk and op=="patterns":
        rules=("Reopen by article with what_shaped_me_read. Check edition_sha256. Activity alone cannot establish intent.",
               "what_shaped_me_read に article を渡し、edition_sha256 を確認します。活動だけで意図を断定しません。")[i]
    if sdk and op=="sources":
        rules=("Only essays opened this turn can be cited.","今回読んだ短文だけを引用できます。")[i]
    keys={k for form in data["forms"] for fields in form.values() for k in fields}
    if "cursor" in keys:
        rules+=(" Reuse filters with cursor=next_cursor."," 条件を保ち cursor=next_cursor で続けます。")[i]
    if "base_revision" in keys:
        rules+=(" Pass the current revision as base_revision."," 現在の版を base_revision に指定します。")[i]
    if "source_ref" in keys:
        rules+=(" source_ref expires at turn end."," source_ref はこのターン限りです。")[i]
    if data["mode"]=="write":
        rules+=(" One entry per turn, saved only after success."," 1ターン1件までで正常終了時のみ保存します。")[i]
    data.update(purpose=title,rules=rules)
    for example in data["examples"]:
        for key,val in example.items():
            if isinstance(val,str) and val in SAMPLES:
                example[key]=SAMPLES[val][i]
    return data


def render(data, lang):
    """Translate generated explanations only. Never edit arbitrary user-supplied values."""
    if lang=="zh":
        return data
    i=int(lang=="ja")
    if isinstance(data,dict):
        if "why" in data and data.get("reason") in WHY:
            data["why"]=WHY[data["reason"]][i]
        if "basis" in data and isinstance(data["basis"],str) and data["basis"].startswith("仅统计未见"):
            data["basis"]=("Counts use all eligible actions and currently available cues. Earlier or simultaneous cues exclude an action. Clock changes and late receipts can affect counts.",
                           "全対象行動と現存する提案記録に基づく集計です。同時または先行する提案は除外し、時計や記録到着のずれで結果が変わることがあります。")[i]
        for value in data.values():
            if isinstance(value,(dict,list)):render(value,lang)
    elif isinstance(data,list):
        for value in data:render(value,lang)
    return data


def suggestion(offer,lang):
    if lang=="zh":return offer.cue
    i=int(lang=="ja")
    action={
        "read_material": ("If a piece on the shelf catches your eye, try it.","本棚に気になる一編があれば、読んでみませんか。"),
        "read_notes": ("You can revisit a relevant note.","心当たりがあれば、前に書いた手記を開いてみては。"),
        "open_draft": ("You could revisit the original draft.","元の下書きに戻ってみるのも一つの手です。"),
        "check_work": ("Check changes and explain any unverified parts.","変更を確かめ、未確認の箇所を説明してください。")}[offer.method][i]
    prefix=(("You chose to keep trying this approach. ","前に続けると決めたやり方です。") if offer.phase=="kept" else
            ("You’re still trying this out. ","まだ試しているところです。"))[i]
    return prefix+action+(" It’s up to you. Keep to what’s allowed here.","試すかどうかは自由です。今回許可された範囲で判断してください。")[i]
