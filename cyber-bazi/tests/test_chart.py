import datetime as dt
import json
import subprocess
import sys
import unittest
from scripts.chart import (CN, UTC, apparent, build, day_details, parse_lunar_input, reading_view,
                           ten_god, terms)
from lunar_python import Solar
try:
    import sxtwl
except ImportError:
    sxtwl=None

BASE={'local':'1996-08-18T14:24:00','tz':'Asia/Shanghai'}
def chart(**q):
    return build(BASE|q)
def candidate(**q):
    return chart(**q)['candidates'][0]
def pillars(c):
    return [p['pillar'] for p in c['pillars'].values()]

class ChartTests(unittest.TestCase):
    def test_lichun_second_boundary(self):
        a=candidate(local='2024-02-04T16:27:06')
        b=candidate(local='2024-02-04T16:27:07')
        self.assertEqual(pillars(a)[:2],['癸卯','乙丑'])
        self.assertEqual(pillars(b)[:2],['甲辰','丙寅'])
        self.assertEqual(a['zodiac'],'兔')
        self.assertEqual(b['zodiac'],'龙')
    def test_jingzhe(self):
        a=candidate(local='2024-03-05T10:22:44'); b=candidate(local='2024-03-05T10:22:45')
        self.assertEqual(pillars(a)[:2],['甲辰','丙寅'])
        self.assertEqual(pillars(b)[:2],['甲辰','丁卯'])
    def test_midterm_does_not_change_month(self):
        for ts in ('2024-02-19T12:13:11','2024-02-19T12:13:13'):
            self.assertEqual(pillars(candidate(local=ts))[1],'丙寅')
    def test_same_utc_different_city(self):
        a=candidate(local='2024-02-04T16:28:00')
        b=candidate(local='2024-02-04T00:28:00',tz='America/Los_Angeles')
        self.assertEqual(a['utc_window'],b['utc_window'])
        self.assertEqual(pillars(a)[:2],pillars(b)[:2])
        self.assertNotEqual(pillars(a)[3],pillars(b)[3])
    def test_midnight_and_zi_modes(self):
        early=candidate(local='2024-02-04T22:59:59')
        late=candidate(local='2024-02-04T23:00:00')
        mid=candidate(local='2024-02-05T00:00:00')
        zi=candidate(local='2024-02-04T23:00:00',day_boundary='zi23')
        self.assertEqual(pillars(early)[2:],['戊戌','癸亥'])
        self.assertEqual(pillars(late)[2:],['戊戌','壬子'])
        self.assertEqual(pillars(zi)[2:],pillars(mid)[2:])
        self.assertEqual(pillars(mid)[2:],['己亥','甲子'])
    def test_ordinary_double_hour_boundary(self):
        a=candidate(local='2024-02-04T12:59:59'); b=candidate(local='2024-02-04T13:00:00')
        self.assertEqual(pillars(a)[3],'戊午'); self.assertEqual(pillars(b)[3],'己未')
    def test_hko_lunar_2023(self):
        # Gregorian-to-Lunar Conversion Table 2023: Feb20 start of regular
        # second month, Mar21 day30, Mar22 repeat second month, Apr20 third month.
        cases=[('2023-02-01T12:00',False,'2023-02-20'),('2023-02-30T12:00',False,'2023-03-21'),
               ('2023-02-01T12:00',True,'2023-03-22'),('2023-03-01T12:00',False,'2023-04-20')]
        for q,leap,d in cases:
            self.assertEqual(str(parse_lunar_input(q,'lunar',leap).date()),d)
        self.assertEqual(day_details(dt.date(2023,3,22))[1],[2023,2,1,True])
    def test_bad_lunar_selector(self):
        with self.assertRaises(ValueError):
            chart(calendar='lunar',local='2023-02-01T12:00')
        with self.assertRaises(ValueError):
            chart(calendar='lunar',local='2024-02-01T12:00',leap_month=True)
        with self.assertRaises(ValueError):
            chart(calendar='lunar',local='2023-02-30T12:00',leap_month=True)
    def test_dst_gap_and_fold(self):
        with self.assertRaisesRegex(ValueError,'clock gap'):
            chart(local='2024-03-10T02:30',tz='America/New_York')
        with self.assertRaisesRegex(ValueError,'Repeated'):
            chart(local='2024-11-03T01:30',tz='America/New_York')
        for f,utc in [(0,'2024-11-03T05:30:00+00:00'),(1,'2024-11-03T06:30:00+00:00')]:
            self.assertEqual(candidate(local='2024-11-03T01:30',tz='America/New_York',fold=f)['utc_window'][0],utc)
    def test_china_historical_dst(self):
        self.assertEqual(candidate(local='1990-07-01T12:00')['utc_window'][0],'1990-07-01T03:00:00+00:00')
    def test_apparent_solar(self):
        utc=dt.datetime(2024,2,10,5,5,tzinfo=UTC)
        shift=(apparent(utc,120)-utc.replace(tzinfo=None)).total_seconds()/60
        self.assertTrue(464<shift<467) # +480min longitude less roughly 14.2min EoT.
        self.assertNotEqual(pillars(candidate(local='2024-02-10T13:05'))[3],
                             pillars(candidate(local='2024-02-10T13:05',clock='apparent',longitude=120))[3])
        # DST must not enter the apparent clock: same instant and longitude.
        a=candidate(local='2024-07-01T13:18',tz='America/New_York',clock='apparent',longitude=-74)
        b=candidate(local='2024-07-01T17:18',tz='UTC',clock='apparent',longitude=-74)
        self.assertEqual(a['clock_window'],b['clock_window'])
    def test_apparent_boundary_warning(self):
        r=chart(local='2024-02-10T13:14',clock='apparent',longitude=120)
        self.assertIn('near_approximate_solar_boundary',r['warnings'])
    def test_uncertain_range(self):
        r=chart(local='2024-02-04T16:27:00',window_end='2024-02-04T16:27:10',luck_gender='female')
        self.assertEqual(len(r['candidates']),2)
        self.assertEqual(r['candidates'][0]['local_window'][1],'2024-02-04T16:27:06')
        self.assertEqual(r['candidates'][1]['local_window'][0],'2024-02-04T16:27:07')
        self.assertIn('multiple_candidates',r['warnings'])
        self.assertIn('luck_at_window_end',r['candidates'][0])
    def test_branch_relationships_and_elements(self):
        c=candidate()
        self.assertEqual(pillars(c),['丙子','丙申','丁亥','丁未'])
        self.assertEqual(c['visible_elements'],{'木':0,'火':4,'土':1,'金':1,'水':2})
        self.assertEqual([h['stem'] for h in c['pillars']['month']['hidden_stems']],['庚','壬','戊'])
        self.assertTrue(any(x['type']=='六害' and x['members']=='子未' for x in c['relations']))
    def test_relationship_value_and_positions(self):
        c=candidate(years=[2025,2026])
        actual={(r['type'],r['members'],tuple(r['positions'])) for r in c['relations']}
        self.assertEqual(actual,{('六害','子未',('year','hour')),('六害','申亥',('month','day'))})
        self.assertIn(('六冲','子午'),{(r['type'],r['members']) for r in c['flow_years'][1]['natal_relations']})
        self.assertEqual(c['pillars']['month']['branch_element_relation_to_day_master'],'我克')
        self.assertEqual(c['pillars']['day']['stem_relation_to_day_master'],'同类')
    def test_calculation_does_not_open_network(self):
        from unittest.mock import patch
        with patch('socket.socket',side_effect=RuntimeError('network denied')):
            self.assertEqual(pillars(candidate(years=[2027],luck_gender='female'))[2],'丁亥')
    def test_ten_gods_for_all_pairs(self):
        from lunar_python.util import LunarUtil
        from scripts.chart import STEMS
        for a in STEMS:
            for b in STEMS:
                self.assertEqual(ten_god(a,b),LunarUtil.SHI_SHEN[a+b])
        self.assertEqual([ten_god('甲',s) for s in STEMS],
                         ['比肩','劫财','食神','伤官','偏财','正财','七杀','正官','偏印','正印'])
    def test_luck_direction_and_sequence(self):
        for gender,yp,direction,first in [('male','甲辰','forward','丁卯'),('female','甲辰','backward','乙丑')]:
            c=candidate(local='2024-02-04T16:27:07',luck_gender=gender,as_of='2030-01-01')
            r=c['luck_at_window_start']; periods=r['periods']
            self.assertEqual(pillars(c)[0],yp)
            self.assertEqual((r['direction'],periods[0]['pillar']),(direction,first))
            self.assertEqual(periods[0]['ends_before_local'],periods[1]['starts_local'])
            if gender=='female':
                self.assertEqual(r['elapsed_seconds'],0)
        for g,d in [('male','backward'),('female','forward')]:
            self.assertEqual(candidate(local='2024-02-04T16:00',luck_gender=g)['luck_at_window_start']['direction'],d)
        self.assertIsNone(candidate()['luck_at_window_start'])
    def test_luck_phase_and_overlaps(self):
        r=candidate(luck_gender='female',years=[2026],as_of='2026-12-15')
        self.assertEqual([p['phase'] for p in r['luck_at_window_start']['periods']][:4],['past','past','current','future'])
        f=r['flow_years'][0]
        self.assertEqual(f['pillar'],'丙午')
        self.assertEqual(len(f['luck_overlaps_local']),1)
    def test_flow_years_and_term_inventory(self):
        r=chart(years=[2024,2025,2024])
        a=r['candidates'][0]['flow_years']
        self.assertEqual([k['pillar'] for k in a],['甲辰','乙巳'])
        self.assertEqual(a[0]['ends_before_utc'],a[1]['starts_utc'])
        terms=next(iter(r['solar_terms_by_utc_plus_8_year'].values()))
        self.assertEqual(len(terms),24)
        self.assertEqual(sum(x['is_jie'] for x in terms),12)
    def test_reduced_output(self):
        data=reading_view(chart(luck_gender='female',years=[2026]))
        s=json.dumps(data,ensure_ascii=False)
        for token in ('1996','Asia/Shanghai','utc_window','elapsed_seconds','longitude','starts_local','1990'):
            self.assertNotIn(token,s)
        self.assertEqual(data['view'],'reduced_not_anonymous')
    def test_cli_error_is_not_echoed(self):
        p=subprocess.run([sys.executable,'scripts/chart.py'],input='{"private-very-sensitive":"hidden"}',
                         text=True,capture_output=True)
        self.assertEqual(p.returncode,2); self.assertEqual(p.stdout,'')
        self.assertNotIn('private-very-sensitive',p.stderr)
    def test_cli_determinism_and_markdown(self):
        cmd=[sys.executable,'scripts/chart.py']
        input_data=json.dumps(BASE|{'luck_gender':'female','years':[2026]})
        def call(args):
            return subprocess.run(cmd+args,input=input_data,text=True,capture_output=True,check=True).stdout
        self.assertEqual(call([]),call([]))
        self.assertIn('丙子 / 丙申 / 丁亥 / 丁未',call(['--format','md','--mode','quick']))
        self.assertIn('大运',call(['--format','md','--mode','deep']))
    def test_bounds_and_bad_schema(self):
        for q in ({'local':'1900-01-01T12:00'},{'local':'1996-08-18'},{'longitude':120},
                  {'tz':'../something'},{'fold':False},{'as_of':[]},{'clock':'apparent','longitude':True},
                  {'luck_count':0},{'years':[2100]},{'window_end':'1996-08-18T20:00'}):
            with self.subTest(q=q),self.assertRaises(ValueError):
                chart(**q)
        for y in (1901,2099):
            self.assertEqual(len(next(iter(chart(local=f'{y}-12-31T23:55')
                                     ['solar_terms_by_utc_plus_8_year'].values()))),24)

    def test_hko_twenty_four_minute_labels_2024(self):
        # Factual values transcribed from the HKO 2024 open solar terms XML (UTC+8).
        hko=('0106 04:49;0120 22:07;0204 16:27;0219 12:13;0305 10:23;0320 11:06;'
             '0404 15:02;0419 22:00;0505 08:10;0520 21:00;0605 12:10;0621 04:51;'
             '0706 22:20;0722 15:44;0807 08:09;0822 22:55;0907 11:11;0922 20:44;'
             '1008 03:00;1023 06:15;1107 06:20;1122 03:56;1206 23:17;1221 17:21')
        ours=[x.astimezone(CN) for x,_ in terms(2024) if x.astimezone(CN).year==2024]
        for a,b in zip(ours,hko.split(';'),strict=True):
            official=dt.datetime.strptime('2024'+b,'%Y%m%d %H:%M').replace(tzinfo=CN)
            self.assertLessEqual(abs((a-official).total_seconds()),60,(a,official))

@unittest.skipIf(sxtwl is None,'sxtwl optional audit dependency unavailable')
class IndependentCalendar(unittest.TestCase):
    def test_731_daily_lunar_dates_and_day_pillars(self):
        from scripts.chart import STEMS,BRANCHES
        for i in range(731):
            d=dt.date(2023,1,1)+dt.timedelta(days=i)
            ours,lunar=day_details(d)
            ext=sxtwl.fromSolar(d.year,d.month,d.day)
            self.assertEqual(lunar,[ext.getLunarYear(),ext.getLunarMonth(),ext.getLunarDay(),ext.isLunarLeap()],str(d))
            p=ext.getDayGZ()
            self.assertEqual(ours,STEMS[p.tg]+BRANCHES[p.dz],str(d))
    def test_168_solar_terms_within_minute_between_engines(self):
        for y in (1901,1950,1990,2023,2024,2050,2099):
            ours=[x.astimezone(CN).replace(tzinfo=None) for x,_ in terms(y) if x.astimezone(CN).year==y]
            ext={}
            for z in (*sxtwl.getJieQiByYear(y-1),*sxtwl.getJieQiByYear(y)):
                t=sxtwl.JD2DD(z.jd)
                if t.Y==y:
                    ext[z.jqIndex]=dt.datetime(int(t.Y),int(t.M),int(t.D),int(t.h),int(t.m))+dt.timedelta(seconds=t.s)
            self.assertEqual(len(ours),24)
            self.assertEqual(len(ext),24)
            for a,b in zip(ours,sorted(ext.values())):
                self.assertLessEqual(abs((a-b).total_seconds()),60,(y,a,b))
