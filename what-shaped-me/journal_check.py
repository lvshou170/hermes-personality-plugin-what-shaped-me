"""Static field diagnostics. No lookup, source resolution, proposal, state or data echo."""
import re
from . import journal_help as guide

NOTE = "仅校验参数格式。没有执行、读取记录或提出写入。未核对权限、编号是否存在或当前状态。"
MAX_ISSUES = 8


def field_error(key, value, spec, choices):
    kind=spec["type"]
    if kind=="integer":
        if type(value) is not int:
            return "type","请用整数，不接受布尔值。"
        low,high=spec["minimum"],spec.get("maximum",2**31-1)
        if not low<=value<=high:
            return "range",f"请用 {low} 至 {high} 之间的整数。"
    elif kind=="boolean":
        if type(value) is not bool:
            return "type","请用布尔值。"
    elif kind=="array":
        if type(value) is not list or len(value)>spec["maxItems"]:
            return "size",f'请用最多 {spec["maxItems"]} 项的数组。'
        if any(type(x) is not str or not re.fullmatch(spec["items"]["pattern"],x) for x in value):
            return "format","数组中每个编号应为 24 位小写十六进制。"
        if len(set(value))!=len(value):
            return "duplicate","请去掉重复的编号。"
    elif kind=="string":
        if type(value) is not str:
            return "type","请用字符串。"
        if choices and value not in choices:
            return "choice","可选值为 "+"、".join(choices)+"。"
        if "pattern" in spec and not re.fullmatch(spec["pattern"],value):
            length=40 if key=="cursor" else 24
            return "format",f"应为 {length} 位小写十六进制。"
        if "maxLength" in spec:
            if len(value)>spec["maxLength"]:
                return "length",f'最多 {spec["maxLength"]} 个字符。'
            if not value.strip() or not all(c.isprintable() or c in "\n\t" for c in value):
                return "text","请填写非空文字，控制字符只接受换行和制表符。"


def diagnose(op, fields, properties, reason):
    shapes=guide.GUIDE[op][1]
    alternate=(op=="questions" and "id" not in fields) or (op=="related" and "source_ref" in fields)
    required,optional=shapes[int(alternate)]
    allowed=set(required).union(optional)
    needs=list(required)
    if op in ("revisit","revise") and ("review_of" in fields or "outcome" in fields):
        needs.extend(("review_of","outcome","thought"))
    if op=="revisit" and fields.get("effect","open")!="open":
        needs.append("thought")
    for key in dict.fromkeys(needs):
        if key not in fields:
            yield key,"missing","当前组合需要这个字段。"
    # Only output field names from the local schema. Never serialize a submitted value.
    for key,spec in properties.items():
        if key not in fields:
            continue
        if key not in allowed:
            if op=="related" and key in ("id","entry_revision"):
                yield key,"conflict","source_ref 与 id、entry_revision 两种起点只能选一种。"
            elif op=="questions" and key=="entry_revision":
                yield key,"requires_id","按修订号查看时需要 id。"
            else:
                yield key,"unexpected","这个操作不接受该字段。"
            continue
        choices=guide.NARROW.get((op,key),spec.get("enum"))
        if op=="questions" and alternate and key=="resolution":
            choices=choices[1:]
        error=field_error(key,fields[key],spec,choices)
        if error:
            yield key,*error
        elif key=="practice" and fields.get("category","method")!="method":
            yield key,"category","仅 method 类别可以指定 practice。"
        elif key=="keep" and (fields[key] is not True or fields.get("effect")!="supports"):
            yield key,"condition","仅在 effect=supports 时可填 keep=true，否则省略。"
    if reason=="use_one_to_six_terms":
        yield "query","terms","请提供一至六个不同的检索词。"
    if reason=="invalid_prior_revision":
        if op=="compare":
            yield "from_revision","order","from_revision 必须小于 entry_revision。"
        elif op in ("thread","answer_history"):
            yield "question_of","order","question_of 不能超过 entry_revision。"
        elif op=="amend_answer":
            yield "previous_response","order","须满足 question_of < previous_response <= base_revision。"
        elif op=="respond":
            yield "question_of","order","question_of 不能超过 base_revision。"
        elif op=="reassess":
            yield "previous_assessment","order","须满足 review_of < previous_assessment <= base_revision。"
        else:
            yield "review_of","order","review_of 不能超过 base_revision。"


def check(request, schema, validate, invalid):
    """Only validate decides acceptance. Diagnostics explain refusals, never grant permission."""
    target=request["about"]
    fields={k:v for k,v in request.items() if k not in ("op","about","check_fields")}
    try:
        validate(dict(op=target,**fields))
    except invalid as error:
        issues=[dict(field=key,code=code,hint=hint)
                for key,code,hint in diagnose(target,fields,schema["parameters"]["properties"],str(error))]
        if not issues:
            issues.append(dict(field=None,code="invalid_request",hint="请对照该操作的用法检查字段组合。"))
        return dict(operation=target,valid=False,issues=issues[:MAX_ISSUES],truncated=len(issues)>MAX_ISSUES,note=NOTE)
    return dict(operation=target,valid=True,issues=[],truncated=False,note=NOTE)
