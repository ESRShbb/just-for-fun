"""Cyber Bazi reproducible calculation engine; offline, stdin/stdout only."""
import argparse
import calendar
import json
import math
import re
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from importlib.metadata import version
from importlib.resources import files
from zoneinfo import ZoneInfo

from lunar_python import Lunar, LunarYear, Solar
from lunar_python.util import LunarUtil

UTC = timezone.utc
CN = timezone(timedelta(hours=8))
SECOND = timedelta(seconds=1)
STEMS = '甲乙丙丁戊己庚辛壬癸'
BRANCHES = '子丑寅卯辰巳午未申酉戌亥'
ELEMENTS = '木火土金水'
BRANCH_ELEMENTS = dict(zip(BRANCHES, '水土木木土火火土金金土水'))
CYCLE = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]
JIE = {'立春','惊蛰','清明','立夏','芒种','小暑','立秋','白露','寒露','立冬','大雪','小寒'}
ALIASES = {'DA_XUE':'大雪','XIAO_HAN':'小寒','LI_CHUN':'立春','JING_ZHE':'惊蛰','DONG_ZHI':'冬至','DA_HAN':'大寒','YU_SHUI':'雨水'}
PAIR_RULES = {'六合':'子丑 寅亥 卯戌 辰酉 巳申 午未','六冲':'子午 丑未 寅申 卯酉 辰戌 巳亥',
              '六害':'子未 丑午 寅巳 卯辰 申亥 酉戌','六破':'子酉 丑辰 寅亥 卯午 巳申 未戌',
              '两支刑':'子卯'}
TRIPLES = {'三合':'申子辰 亥卯未 寅午戌 巳酉丑','三刑':'寅巳申 丑戌未'}
STEM_PAIRS = '甲己 乙庚 丙辛 丁壬 戊癸'
LABELS = ('year', 'month', 'day', 'hour')

def stem_element(s):
    return ELEMENTS[STEMS.index(s) // 2]

def ten_god(day, other):
    a, b = STEMS.index(day), STEMS.index(other)
    # Relative position in the productive cycle: peer, output, wealth, control, resource.
    return [('比肩','劫财'),('食神','伤官'),('偏财','正财'),('七杀','正官'),('偏印','正印')][
        (b//2-a//2)%5][(a-b)%2]

def element_relation(day, other):
    step=(ELEMENTS.index(other)-ELEMENTS.index(day))%5
    return ('同类','我生','我克','克我','生我')[step]

def parse_local(raw):
    if not isinstance(raw,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?', raw):
        raise ValueError('Use YYYY-MM-DDTHH:MM[:SS], without a UTC offset.')
    dt = datetime.fromisoformat(raw)
    if not 1901 <= dt.year <= 2099:
        raise ValueError('Supported civil input years: 1901–2099.')
    return dt

def parse_lunar_input(raw, kind, leap):
    if kind != 'lunar':
        if kind != 'gregorian' or leap:
            raise ValueError('calendar must be gregorian or lunar; leap_month is only for lunar input.')
        return parse_local(raw)
    # Gregorian parsing of lunar 02-30 would incorrectly reject a valid date.
    if not isinstance(raw,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?',raw):
        raise ValueError('Use YYYY-MM-DDTHH:MM[:SS].')
    y,m,d = map(int,raw[:10].split('-'))
    t = datetime.fromisoformat('2000-01-01'+raw[10:]).time()
    if not 1901<=y<=2099 or not 1<=m<=12 or not 1<=d<=30:
        raise ValueError('Lunar date outside supported range.')
    month = -m if leap else m
    mn = LunarYear.fromYear(y).getMonth(month)
    if mn is None or d>mn.getDayCount():
        raise ValueError('Invalid lunar date or leap month for that year.')
    ss = Lunar.fromYmdHms(y,month,d,t.hour,t.minute,t.second).getSolar()
    return parse_local(ss.toYmdHms().replace(' ','T'))

def tz_for(key):
    if not isinstance(key,str) or not re.fullmatch(r'[A-Za-z0-9_+\-]+(?:/[A-Za-z0-9_+\-]+)*',key):
        raise ValueError('Use an IANA time-zone identifier.')
    try:
        with files('tzdata.zoneinfo').joinpath(*key.split('/')).open('rb') as fp:
            return ZoneInfo.from_file(fp,key)
    except (FileNotFoundError, IsADirectoryError, ValueError) as e:
        raise ValueError('Unknown IANA time-zone identifier.') from e

def utc_instant(dt, tz, fold):
    candidates = {}
    for f in (0,1):
        local = dt.replace(tzinfo=tz,fold=f)
        utc = local.astimezone(UTC)
        if utc.astimezone(tz).replace(tzinfo=None) == dt:
            candidates[f] = utc
    if not candidates:
        raise ValueError('Local time falls in a clock gap (DST/time-zone change).')
    if len(set(candidates.values())) > 1 and fold is None:
        raise ValueError('Repeated local time; provide fold 0 (first) or 1 (second).')
    return candidates[0 if fold is None else fold]

def apparent(utc, longitude):
    t = utc.astimezone(UTC).replace(tzinfo=None)
    hour = (t.hour*3600+t.minute*60+t.second)/3600
    g = 2*math.pi/(365+calendar.isleap(t.year)) * (t.timetuple().tm_yday-1+(hour-12)/24)
    e = 229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)
                 -.014615*math.cos(2*g)-.040849*math.sin(2*g))
    return t+timedelta(minutes=4*longitude+e)

@lru_cache(maxsize=32)
def terms(year):
    table = Solar.fromYmd(year,7,1).getLunar().getJieQiTable()
    result = []
    for label,value in table.items():
        dt = datetime.fromisoformat(value.toYmdHms()).replace(tzinfo=CN).astimezone(UTC)
        result.append((dt,ALIASES.get(label,label)))
    return tuple(sorted(result))

@lru_cache(maxsize=512)
def day_details(d):
    l = Solar.fromYmd(d.year,d.month,d.day).getLunar()
    return l.getDayInGanZhi(), [l.getYear(), abs(l.getMonth()),l.getDay(),l.getMonth()<0]

def frame(utc, clock, day_boundary):
    ct = utc.astimezone(CN).replace(tzinfo=None)
    table = terms(ct.year)
    jie = [(x,k) for x,k in table if k in JIE]
    prev = max((x,k) for x,k in jie if x<=utc)
    after = min((x,k) for x,k in jie if x>utc)
    y = ct.year - (utc < next(x for x,k in jie if k=='立春' and x.astimezone(CN).year==ct.year))
    year = CYCLE[(y-1984)%60]
    month_index = ['立春','惊蛰','清明','立夏','芒种','小暑','立秋','白露','寒露','立冬','大雪','小寒'].index(prev[1])
    month = STEMS[(2*(STEMS.index(year[0])%5)+2+month_index)%10]+BRANCHES[(month_index+2)%12]
    effective = clock.date()+timedelta(days=(day_boundary=='zi23' and clock.hour==23))
    day = day_details(effective)[0]
    hour_index = ((clock.hour+1)//2)%12
    hour = STEMS[(2*(STEMS.index(day[0])%5)+hour_index)%10]+BRANCHES[hour_index]
    return (year,month,day,hour),prev,after

def raw_relations(stems, branches):
    result = []
    for mapping,values in [({'天干五合':STEM_PAIRS},stems),(PAIR_RULES,branches),(TRIPLES,branches)]:
        for label,patterns in mapping.items():
            for seq in patterns.split():
                if set(seq) <= set(values.values()):
                    result.append({'type':label,'members':seq,
                                   'positions':[key for key,val in values.items() if val in seq]})
    for b in '辰午酉亥':
        pos = [key for key,val in branches.items() if val==b]
        if len(pos)>1:
            result.append({'type':'自刑（部分流派）','members':b*2,'positions':pos})
    return result

def add_months(dt,n):
    y,m=divmod(dt.year*12+dt.month-1+n,12)
    return dt.replace(year=y,month=m+1,day=min(dt.day,calendar.monthrange(y,m+1)[1]))

def luck(utc, birth, pillars, prev, after, gender, count, as_of=None):
    if gender is None:
        return None
    yang = STEMS.index(pillars[0][0])%2==0
    step = 1 if yang==(gender=='male') else -1
    edge = after if step==1 else prev
    distance = abs(int((edge[0]-utc).total_seconds()))
    # One source minute becomes two symbolic hours. Then add to the birth civil clock.
    minutes = distance//60
    y, minutes = divmod(minutes,4320)
    m, minutes = divmod(minutes,360)
    d, minutes = divmod(minutes,12)
    h = minutes*2
    start = add_months(add_months(birth,12*y),m)+timedelta(days=d,hours=h)
    runs = []
    for i in range(count):
        gz = CYCLE[(CYCLE.index(pillars[1])+step*(i+1))%60]
        begin,end = add_months(start,120*i),add_months(start,120*(i+1))
        phase = None if as_of is None else ('past' if as_of>=end.date() else 'future' if as_of<begin.date() else
                                          'transition_day' if as_of==begin.date() else 'current')
        runs.append({'pillar':gz,'starts_local':begin.isoformat(),'ends_before_local':end.isoformat(),'phase':phase})
    return {'direction':'forward' if step==1 else 'backward','reference_jie':edge[1],
            'reference_utc':edge[0].isoformat(),'elapsed_seconds':distance,
            'starting_age':{'years':y,'months':m,'days':d,'hours':h},
            'first_transition_local':start.isoformat(),'periods':runs}

def natal_details(pillars):
    day=pillars[2][0]
    details={}
    visible=Counter()
    hidden=Counter()
    for key,p in zip(LABELS,pillars):
        s,b=p
        hs=LunarUtil.ZHI_HIDE_GAN[b]
        visible.update([stem_element(s),BRANCH_ELEMENTS[b]])
        hidden.update(stem_element(a) for a in hs)
        details[key]={'pillar':p,'stem_element':stem_element(s),'branch_element':BRANCH_ELEMENTS[b],
                      'stem_polarity':'阳' if STEMS.index(s)%2==0 else '阴',
                      'branch_polarity':'阳' if BRANCHES.index(b)%2==0 else '阴',
                      'stem_ten_god':None if key=='day' else ten_god(day,s),
                      'stem_relation_to_day_master':element_relation(stem_element(day),stem_element(s)),
                      'branch_element_relation_to_day_master':element_relation(stem_element(day),BRANCH_ELEMENTS[b]),
                      'hidden_stems':[{'stem':a,'element':stem_element(a),'ten_god':ten_god(day,a)} for a in hs],
                      'nayin':LunarUtil.NAYIN[p]}
    def counts(c):
        return {e:c[e] for e in ELEMENTS}
    return {'pillars':details,'visible_elements':counts(visible),'hidden_elements':counts(hidden),
            'day_master':day,'zodiac':'鼠牛虎兔龙蛇马羊猴鸡狗猪'[BRANCHES.index(pillars[0][1])],
            'month_command':pillars[1][1],
            'root_clues':{k:('same_stem' if any(h['stem']==day for h in p['hidden_stems'])
                            else 'same_element' if any(h['element']==stem_element(day) for h in p['hidden_stems'])
                            else 'none') for k,p in details.items()},
            'relations':raw_relations(dict(zip(LABELS,(p[0] for p in pillars))),
                                      dict(zip(LABELS,(p[1] for p in pillars))))}

def annual(year,pillars):
    start = next(x for x,k in terms(year) if k=='立春' and x.astimezone(CN).year==year)
    end = next(x for x,k in terms(year+1) if k=='立春' and x.astimezone(CN).year==year+1)
    y=CYCLE[(year-1984)%60]
    ss=dict(zip(LABELS+('annual',),(i[0] for i in (*pillars,y))))
    bb=dict(zip(LABELS+('annual',),(i[1] for i in (*pillars,y))))
    return {'label_year':year,'pillar':y,'starts_utc':start.isoformat(),'ends_before_utc':end.isoformat(),
            'natal_relations':[v for v in raw_relations(ss,bb) if 'annual' in v['positions']]}

def flow_with_luck(flow, periods, pillars, tz):
    """Match civil-label intervals; a flow year may overlap two luck periods."""
    begin = datetime.fromisoformat(flow['starts_utc']).astimezone(tz).replace(tzinfo=None)
    end = datetime.fromisoformat(flow['ends_before_utc']).astimezone(tz).replace(tzinfo=None)
    out = []
    for period in periods:
        lo=max(begin,datetime.fromisoformat(period['starts_local']))
        hi=min(end,datetime.fromisoformat(period['ends_before_local']))
        if lo>=hi:
            continue
        values=(*pillars,period['pillar'],flow['pillar'])
        keys=LABELS+('luck','annual')
        matches=raw_relations(dict(zip(keys,(p[0] for p in values))),
                              dict(zip(keys,(p[1] for p in values))))
        out.append({'luck_pillar':period['pillar'],'starts_local':lo.isoformat(),
                    'ends_before_local':hi.isoformat(),'relations':[x for x in matches
                        if 'annual' in x['positions'] and 'luck' in x['positions']]})
    return out

def reading_view(report):
    # Data minimization, not anonymization: four pillars can still be identifying.
    out={'schema_version':report['schema_version'],'view':'reduced_not_anonymous',
         'warnings':report['warnings'],'clock':report['conventions']['clock'],
         'day_boundary':report['conventions']['day_boundary'],'candidates':[]}
    for c in report['candidates']:
        x={k:c[k] for k in ('pillars','visible_elements','hidden_elements','day_master',
                            'zodiac','month_command','root_clues','relations')}
        x['flow_years']=[{k:y[k] for k in ('label_year','pillar','natal_relations')} for y in c['flow_years']]
        if c['luck_at_window_start']:
            x['luck_sequence']=[p['pillar'] for p in c['luck_at_window_start']['periods']]
        out['candidates'].append(x)
    return out

def build(q):
    if not isinstance(q,dict):
        raise ValueError('Expected a JSON object.')
    allowed={'calendar','local','window_end','leap_month','tz','fold','clock','longitude','day_boundary',
             'luck_gender','luck_count','years','as_of'}
    if q.keys()-allowed:
        raise ValueError('Unknown fields. Do not put names, city labels or personal background in the calculation input.')
    kind=q.get('calendar','gregorian')
    leap=q.get('leap_month',False)
    if type(leap) is not bool or (kind=='lunar' and 'leap_month' not in q):
        raise ValueError('Specify leap_month as true or false for lunar input.')
    if 'window_end' in q and kind!='gregorian':
        raise ValueError('Use a Gregorian local-time interval after converting the lunar date.')
    birth=parse_lunar_input(q.get('local'),kind,leap)
    end=parse_local(q['window_end']) if 'window_end' in q else birth
    if not birth<=end<=birth+timedelta(hours=4):
        raise ValueError('Time window must be ordered and at most four hours; narrow or split it.')
    tz=tz_for(q.get('tz'))
    fold=q.get('fold')
    if fold is not None and (type(fold) is not int or fold not in (0,1)):
        raise ValueError('fold must be 0, 1 or omitted.')
    clock=q.get('clock','civil')
    day_rule=q.get('day_boundary','midnight')
    if clock not in ('civil','apparent') or day_rule not in ('midnight','zi23'):
        raise ValueError('clock: civil/apparent; day_boundary: midnight/zi23.')
    lon=q.get('longitude')
    if clock=='apparent' and (type(lon) not in (float,int) or not -180<=lon<=180):
        raise ValueError('Apparent solar clock needs longitude in degrees east (-180 to 180).')
    if clock=='civil' and lon is not None:
        raise ValueError('Longitude is only used for clock=apparent.')
    years=q.get('years',[])
    count=q.get('luck_count',10)
    gender=q.get('luck_gender')
    if gender not in (None,'male','female') or type(count) is not int or not 1<=count<=16:
        raise ValueError('luck_gender: male/female or omit; luck_count: 1–16.')
    if not isinstance(years,list) or len(years)>80 or any(type(y) is not int or not 1901<=y<=2099 for y in years):
        raise ValueError('Supply up to 80 flow years between 1901 and 2099.')
    label=q.get('as_of')
    as_of=date.fromisoformat(label) if isinstance(label,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',label) else None
    if 'as_of' in q and as_of is None:
        raise ValueError('as_of must be an ISO date.')
    samples=[]
    warnings=set()
    # Every civil second is examined for an interval. No second-level astronomy accuracy is implied.
    for i in range(int((end-birth).total_seconds())+1):
        wall=birth+i*SECOND
        utc=utc_instant(wall,tz,fold)
        model_time=wall if clock=='civil' else apparent(utc,lon)
        pp,prev,nxt=frame(utc,model_time,day_rule)
        if min(abs((utc-edge[0]).total_seconds()) for edge in (prev,nxt))<=120:
            warnings.add('near_term_boundary')
        if clock=='apparent':
            position = (model_time.hour*3600+model_time.minute*60+model_time.second-3600)%7200
            if min(position,7200-position)<=120 or (day_rule=='midnight' and
                min((model_time-datetime.combine(model_time.date(),datetime.min.time())).total_seconds(),
                    (datetime.combine(model_time.date()+timedelta(days=1),datetime.min.time())-model_time).total_seconds())<=120):
                warnings.add('near_approximate_solar_boundary')
        # Preserve every run of equal pillars and Jie branch; exact age still varies with input time.
        state=(pp,prev,nxt)
        data=(wall,utc,model_time)
        if not samples or samples[-1][0]!=state:
            samples.append((state,[data,data]))
        else:
            samples[-1][1][1]=data
    candidates=[]
    for (pp,prev,nxt),(first,last) in samples:
        result=natal_details(pp)
        wall,utc,model=first
        result.update({'local_window':[first[0].isoformat(),last[0].isoformat()],
                       'utc_window':[first[1].isoformat(),last[1].isoformat()],
                       'clock_window':[first[2].isoformat(timespec='seconds'),last[2].isoformat(timespec='seconds')],
                       'lunar_date_at_first_local_date':day_details(wall.date())[1],
                       'luck_at_window_start':luck(utc,wall,pp,prev,nxt,gender,count,as_of),
                       'flow_years':[annual(y,pp) for y in sorted(set(years))]})
        if first!=last:
            w,u,_=last
            result['luck_at_window_end']=luck(u,w,pp,prev,nxt,gender,count,as_of)
        else:
            run=result['luck_at_window_start']
            if run:
                for flow in result['flow_years']:
                    flow['luck_overlaps_local']=flow_with_luck(flow,run['periods'],pp,tz)
        candidates.append(result)
    if birth!=end:
        warnings.add('birth_time_interval')
    if len(candidates)>1:
        warnings.add('multiple_candidates')
    if gender is None:
        warnings.add('luck_not_calculated_without_convention')
    solar_years=sorted({int(first[1].astimezone(CN).year) for _,(first,_) in samples}|
                       {int(last[1].astimezone(CN).year) for _,(_,last) in samples})
    solar_terms={str(y):[{'name':n,'utc':x.isoformat(),'is_jie':n in JIE}
                         for x,n in terms(y) if x.astimezone(CN).year==y] for y in solar_years}
    return {'schema_version':'1.0','solar_terms_by_utc_plus_8_year':solar_terms,'engine_version':'0.1.0','dependencies':{n:version(n) for n in ('lunar-python','tzdata')},
            'conventions':{'tz':tz.key,'fold':fold,'clock':clock,'longitude':lon,'day_boundary':day_rule,
            'year_boundary':'lichun_instant','month_boundary':'12_jie_instants','term_source_basis':'UTC+08',
            'lunar_basis':'Chinese UTC+08 calendar date mapping','luck_rule':'year-stem-polarity/v1; floor source elapsed minutes',
            'luck_gender':gender,'as_of':str(as_of) if as_of else None},
            'warnings':sorted(warnings),'candidates':candidates}

def markdown(report, mode):
    t=report['conventions']
    lines=['# 赛博算命｜计算底稿','', '> 历法可复算；传统象征不具备已证实的命运预测能力。','',
           f"时区：{t['tz']}；时钟：{t['clock']}；换日：{t['day_boundary']}；年/月按立春/十二节交界。",
           '提示：'+('、'.join(report['warnings']) or '无额外边界标记。')]
    for i,c in enumerate(report['candidates'],1):
        lines+=['',f'## 候选 {i}｜'+ ' 至 '.join(c['local_window']),
                '四柱（年/月/日/时）：'+' / '.join(p['pillar'] for p in c['pillars'].values()),
                '日主：'+c['day_master']+'（以日柱天干作解释参照）；生肖：'+c['zodiac'],
                '表层五行（仅计数，不等于旺衰）：'+'；'.join(f'{k} {v}' for k,v in c['visible_elements'].items())]
        if mode=='quick':
            continue
        lines+=['','| 柱 | 干支 | 天干十神 | 藏干·十神 | 纳音 |','|---|---|---|---|---|']
        for key,p in c['pillars'].items():
            hidden='、'.join(x['stem']+'·'+x['ten_god'] for x in p['hidden_stems'])
            lines.append(f"| {dict(zip(LABELS,'年月日时'))[key]} | {p['pillar']} | {p['stem_ten_god'] or '日主'} | {hidden} | {p['nayin']} |")
        lines+=['','月令参照：'+c['month_command']+'；根气线索：'+
                '；'.join(f'{k} {v}' for k,v in c['root_clues'].items()),
                '藏干次数（无权重）：'+'；'.join(f'{k} {v}' for k,v in c['hidden_elements'].items()),
                '传统关系（仅识别出现，不断合化或吉凶）：'+
                ('；'.join(x['type']+' '+x['members'] for x in c['relations']) or '未命中本版规则。')]
        for k,label in [('luck_at_window_start','起点'),('luck_at_window_end','终点')]:
            if c.get(k):
                run=c[k]
                lines+=['',f"### 大运｜候选{label}（{run['direction']}，参照{run['reference_jie']}）",
                        '起运年龄（年/月/日/时）：'+'/'.join(map(str,run['starting_age'].values())),
                        '| 干支 | 开始（当地钟表标签） | 阶段 |','|---|---|---|']
                phases={'past':'已历','current':'当前','future':'未来','transition_day':'交运日',None:'未指定 as_of'}
                lines += [f"| {p['pillar']} | {p['starts_local']} | {phases[p['phase']]} |" for p in run['periods']]
        if c['flow_years']:
            lines+=['','### 流年（不从 1 月 1 日起算）','| 立春年份 | 干支 | 开始（UTC） | 与原局的规则匹配 |',
                    '|---|---|---|---|']
            lines += [f"| {y['label_year']} | {y['pillar']} | {y['starts_utc']} | "+
                      ('；'.join(t['type']+' '+t['members'] for t in y['natal_relations']) or '无')+' |' for y in c['flow_years']]
    return '\n'.join(lines)+'\n'

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--format',choices=['json','md','reading-json'],default='json')
    ap.add_argument('--mode',choices=['quick','deep'],default='deep',help='Markdown rendering only; JSON is complete.')
    ax=ap.parse_args()
    try:
        result=build(json.load(sys.stdin))
    except (ValueError,TypeError,OverflowError):
        exc=sys.exc_info()[1]
        # JSON decoding messages or datetime validation may include raw values; never echo input.
        message=str(exc)
        if not message.startswith(('Use ', 'Expected ', 'Unknown ', 'Supported ', 'Local ', 'Repeated ', 'Invalid lunar',
                                    'Lunar date ', 'calendar must ', 'leap_month ', 'Specify ', 'Time window ', 'fold ',
                                    'clock:', 'Longitude ', 'Apparent solar ', 'luck_gender:', 'Supply ', 'as_of ',
                                    'Input ')):
            message='Invalid input. Check the date, clock and input schema.'
        print('cyber-bazi: '+message,file=sys.stderr)
        return 2
    if ax.format=='md':
        print(markdown(result,ax.mode),end='')
    else:
        print(json.dumps(reading_view(result) if ax.format=='reading-json' else result,ensure_ascii=False,indent=2))
    return 0

if __name__=='__main__':
    raise SystemExit(main())
