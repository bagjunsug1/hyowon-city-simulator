# -*- coding: utf-8 -*-
"""효원시 운영 시뮬레이터 DEMO 3.3 - Streamlit"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json, random, math
from collections import defaultdict

import random, json, math, os
from collections import defaultdict

MAP_W, MAP_H, TILE = 22, 16, 34
ZONE_COLORS = {
    "미지정":"#d8d8d2", "주거":"#91c987", "상업":"#f0ca69",
    "공업":"#a6a6a6", "업무":"#83b5e8", "녹지":"#69b77d", "도로":"#596574"
}
FACILITIES = {
    "발전소":{"cost":75,"upkeep":1.8,"symbol":"⚡","color":"#f6d36b"},
    "변전소":{"cost":28,"upkeep":0.8,"symbol":"▣","color":"#f0d98b"},
    "정수장":{"cost":42,"upkeep":1.2,"symbol":"💧","color":"#8dd5ef"},
    "하수처리장":{"cost":38,"upkeep":1.1,"symbol":"♧","color":"#8bb7a0"},
    "병원":{"cost":65,"upkeep":2.0,"symbol":"✚","color":"#f29c9c"},
    "보건소":{"cost":28,"upkeep":0.9,"symbol":"✚","color":"#f6b7b7"},
    "경찰서":{"cost":38,"upkeep":1.2,"symbol":"★","color":"#9eb8ec"},
    "소방서":{"cost":36,"upkeep":1.2,"symbol":"◆","color":"#eea16f"},
    "학교":{"cost":40,"upkeep":1.3,"symbol":"學","color":"#e7b5e8"},
    "대학교":{"cost":85,"upkeep":2.3,"symbol":"大","color":"#c6a5e8"},
    "버스정류장":{"cost":7,"upkeep":0.15,"symbol":"B","color":"#a8d4d4"},
    "주차장":{"cost":18,"upkeep":0.35,"symbol":"P","color":"#b6b6c9"},
    "공원":{"cost":16,"upkeep":0.25,"symbol":"♣","color":"#78c88b"},
    "재활용센터":{"cost":30,"upkeep":0.8,"symbol":"♻","color":"#a6c78b"},
}
BUILDING_TYPES = {
    "주거":["단독주택","아파트","주상복합"],
    "상업":["상가","음식점","쇼핑몰"],
    "공업":["공장","물류센터"],
    "업무":["사무실","연구시설"],
}
BUILDING_CAPACITY = {"단독주택":180,"아파트":650,"주상복합":420,"상가":0,"음식점":0,"쇼핑몰":0,
                     "공장":0,"물류센터":0,"사무실":0,"연구시설":0}
BUILD_COST = {"주거":8,"상업":12,"공업":15,"업무":13}
ZONE_TOOL_NAMES = ["주거","상업","공업","업무","녹지"]

class City:
    def __init__(self, seed=23):
        self.seed=seed
        self.rng=random.Random(seed)
        self.year,self.month=2027,1
        self.population=42000
        self.gdp=1850.0
        self.budget=520.0
        self.unemployment=5.8
        self.happiness=68.0
        self.pollution=28.0
        self.crime=22.0
        self.education_level=55.0
        self.land_value=50.0
        self.tax=10.0
        self.corporate_tax=20.0
        self.welfare=55.0
        self.education_budget=50.0
        self.health_budget=45.0
        self.transport_budget=50.0
        self.environment_budget=40.0
        self.safety_budget=45.0
        self.transit_subsidy=50.0
        self.congestion_fee=0
        self.grid=[["미지정" for _ in range(MAP_W)] for _ in range(MAP_H)]
        self.roads=set()
        self.buildings={}
        self.facilities={}
        self.landmark=(MAP_W//2,MAP_H//2)
        self.history=defaultdict(list)
        self.events=["효원시가 출범했습니다. 도시계획을 확인하고 기반시설을 확충하세요."]
        self.last_month_built=[]
        self.monthly_visitors=0
        self.init_map()
        self.recalc()

    def init_map(self):
        # 도시의 십자 간선도로와 중앙 광장
        cx,cy=self.landmark
        for x in range(MAP_W):
            self.grid[cy][x]="도로"; self.roads.add((x,cy))
        for y in range(MAP_H):
            self.grid[y][cx]="도로"; self.roads.add((cx,y))
        self.grid[cy][cx]="녹지"
        for y in range(MAP_H):
            for x in range(MAP_W):
                if (x,y) in self.roads or (x,y)==self.landmark: continue
                if y<5: zone="주거"
                elif y<10: zone="상업" if x<cx else "업무"
                else: zone="공업" if x<cx else "녹지"
                self.grid[y][x]=zone
        self.buildings[self.landmark]={"type":"효원시 시계탑 광장","level":1,"age":0}
        # 시작 시설
        for p,f in [((2,2),"학교"),((3,12),"발전소"),((17,12),"정수장"),((18,3),"병원"),
                    ((17,7),"경찰서"),((4,7),"버스정류장"),((16,8),"버스정류장")]:
            self.facilities[p]=f

    def count_fac(self, name):
        return sum(1 for f in self.facilities.values() if f==name)

    def counts(self):
        result=defaultdict(int)
        for b in self.buildings.values():
            typ=b["type"]
            if typ=="효원시 시계탑 광장": continue
            for z,types in BUILDING_TYPES.items():
                if typ in types: result[z]+=1
        return result

    def recalc(self):
        self.zone_counts=defaultdict(int)
        for row in self.grid:
            for z in row: self.zone_counts[z]+=1
        self.building_counts=self.counts()
        self.power_supply=75+self.count_fac("발전소")*95+self.count_fac("변전소")*18
        self.power_demand=24+self.population/1050+self.building_counts["공업"]*7+self.building_counts["업무"]*3+self.building_counts["상업"]*1.8
        self.water_supply=60+self.count_fac("정수장")*90
        self.water_demand=18+self.population/1250+self.building_counts["공업"]*3.5+self.building_counts["주거"]*1.2
        self.sewage_capacity=55+self.count_fac("하수처리장")*85
        self.sewage_load=self.water_demand*.78
        self.hospital_capacity=1800+self.count_fac("병원")*10500+self.count_fac("보건소")*2200
        self.school_capacity=4500+self.count_fac("학교")*6500+self.count_fac("대학교")*2500
        self.police_capacity=6500+self.count_fac("경찰서")*12500
        self.fire_capacity=2+self.count_fac("소방서")*5
        self.power_ratio=min(1.25,self.power_supply/max(1,self.power_demand))
        self.water_ratio=min(1.25,self.water_supply/max(1,self.water_demand))
        self.sewage_ratio=min(1.25,self.sewage_capacity/max(1,self.sewage_load))
        self.health_ratio=min(1.2,self.hospital_capacity/max(1,self.population*.13))
        self.school_ratio=min(1.2,self.school_capacity/max(1,self.population*.19))
        self.police_ratio=min(1.2,self.police_capacity/max(1,self.population*.075))
        self.transit_stops=self.count_fac("버스정류장")
        self.transit_share=min(.72,.12+self.transit_stops*.025+self.transit_subsidy*.0018+self.transport_budget*.0008)
        self.road_capacity=max(600, self.roads.__len__()*95+self.transport_budget*12)
        self.traffic_demand=self.population*.24*(1-self.transit_share)+self.building_counts["상업"]*85
        self.congestion=self.traffic_demand/max(1,self.road_capacity)
        self.land_value=max(15,min(180,50+self.transit_stops*1.2+self.count_fac("공원")*.8+self.congestion*5-self.pollution*.12))
        # 월간 재정 추정치: tick()에서 사용하는 동일한 수입·지출 산식
        self.monthly_revenue=(self.population/10000*(self.tax*.21+self.corporate_tax*.085)+self.gdp*.0014)
        facility_upkeep=sum(FACILITIES[f]["upkeep"] for f in self.facilities.values())
        self.monthly_expense=(3.0+self.population/10000*(self.welfare*.014+self.education_budget*.010+self.health_budget*.010+
            self.transport_budget*.009+self.environment_budget*.006+self.safety_budget*.008)+facility_upkeep)
        self.monthly_balance=self.monthly_revenue-self.monthly_expense

    def zone_at(self,x,y,z):
        if (x,y)==self.landmark or (x,y) in self.roads or (x,y) in self.facilities or (x,y) in self.buildings:
            return False,"도로·시설·건물이 있는 칸은 용도지역을 변경할 수 없습니다."
        self.grid[y][x]=z
        return True,"용도지역을 변경했습니다."

    def build_road(self,x,y):
        p=(x,y)
        if p==self.landmark or p in self.facilities or p in self.buildings: return False,"해당 위치에는 도로를 건설할 수 없습니다."
        if p in self.roads: return False,"이미 도로가 있습니다."
        cost=2.5
        if self.budget<cost: return False,"도로 건설 예산이 부족합니다."
        self.budget-=cost; self.roads.add(p); self.grid[y][x]="도로"
        return True,"도로를 건설했습니다. 비용 2.5억 원"

    def build_facility(self,x,y,name):
        p=(x,y)
        if p==self.landmark or p in self.roads or p in self.buildings or p in self.facilities:
            return False,"이 칸은 건설할 수 없습니다. 빈 땅을 선택하세요."
        if self.budget<FACILITIES[name]["cost"]: return False,"건설 예산이 부족합니다."
        self.budget-=FACILITIES[name]["cost"]
        self.facilities[p]=name
        return True,f"{name} 건설 완료 · {FACILITIES[name]['cost']}억 원"

    def demolish(self,x,y):
        p=(x,y)
        if p==self.landmark: return False,"시계탑 광장은 효원시의 고정 랜드마크입니다. 철거할 수 없습니다."
        if p in self.buildings:
            typ=self.buildings[p]["type"]
            del self.buildings[p]
            cost=1.0
        elif p in self.facilities:
            typ=self.facilities[p]
            del self.facilities[p]
            cost=2.0
        elif p in self.roads:
            self.roads.remove(p); self.grid[y][x]="미지정"; cost=1.0; typ="도로"
        else: return False,"선택한 칸에 철거할 대상이 없습니다."
        self.budget-=cost
        self.recalc()
        return True,f"{typ} 철거 완료 · 철거 비용 {cost:.1f}억 원"

    def service_coverage(self, kind):
        if kind=="의료": ratio=self.health_ratio
        elif kind=="교육": ratio=self.school_ratio
        elif kind=="치안": ratio=self.police_ratio
        else: ratio=1
        return min(100,ratio*100)

    def tick(self):
        self.month+=1
        if self.month>12: self.month=1; self.year+=1
        self.recalc()
        infra=min(1.0,self.power_ratio,self.water_ratio,self.sewage_ratio)
        service=min(1.0,(self.health_ratio+self.school_ratio+self.police_ratio)/3)
        congestion_penalty=max(0,self.congestion-.75)
        jobs=min(1.2,(self.building_counts["상업"]*95+self.building_counts["공업"]*190+self.building_counts["업무"]*160+1500)/max(1,self.population*.47))
        growth=.00018+(jobs-.78)*.0011+(self.happiness-65)*.000025+(infra-.85)*.0015-congestion_penalty*.001
        growth=max(-.018,min(.02,growth))
        migration=int(self.population*growth)
        self.population=max(1000,self.population+migration)
        self.unemployment=max(2,min(24,self.unemployment+(0.79-jobs)*.19+(1-infra)*.25-congestion_penalty*.2-.02))
        self.gdp=max(100,self.gdp*(1+.0035+(1-self.unemployment/100)*infra*.002-(self.corporate_tax-20)*.00035-congestion_penalty*.001))
        revenue=self.population/10000*(self.tax*.21+self.corporate_tax*.085)+self.gdp*.0014
        facility_upkeep=sum(FACILITIES[f]["upkeep"] for f in self.facilities.values())
        expense=3.0+self.population/10000*(self.welfare*.014+self.education_budget*.010+self.health_budget*.010+
                    self.transport_budget*.009+self.environment_budget*.006+self.safety_budget*.008)+facility_upkeep
        self.budget=max(-10000,min(100000,self.budget+revenue-expense))
        self.pollution=max(0,min(100,self.pollution+self.building_counts["공업"]*.11+self.congestion*.18-
                                 self.environment_budget*.012-self.count_fac("공원")*.08-self.count_fac("재활용센터")*.16))
        self.crime=max(2,min(90,self.crime+(1-self.police_ratio)*.20+(self.unemployment-6)*.018-self.safety_budget*.0012))
        self.education_level=max(0,min(100,self.education_level+(self.school_ratio-.7)*.10+self.education_budget*.0015))
        self.happiness=max(0,min(100,self.happiness+(service-.68)*.65+(infra-.82)*.8-congestion_penalty*.9-
                                 self.unemployment*.018-self.crime*.006+self.welfare*.0018))
        self.monthly_visitors=int(500+self.count_fac("버스정류장")*85+self.count_fac("공원")*110+self.building_counts["상업"]*75)
        # 시계탑 영향권: 중심 3칸 이내 상업시설에 유동인구·매출 효과
        self.landmark_bonus=10
        self.last_month_built=[]
        candidates=[(x,y,self.grid[y][x]) for y in range(MAP_H) for x in range(MAP_W)
                    if self.grid[y][x] in BUILDING_TYPES and (x,y) not in self.buildings and (x,y) not in self.facilities and (x,y) not in self.roads]
        self.rng.shuffle(candidates)
        for x,y,z in candidates:
            if len(self.last_month_built)>=3: break
            existing=self.building_counts[z]
            demand={"주거":max(.2,self.population/42000),"상업":max(.25,(self.population/42000)*(.5+self.gdp/2500)),
                    "공업":max(.2,(1.0-self.unemployment/30)),"업무":max(.2,self.gdp/1800)}[z]
            chance={"주거":.12,"상업":.075,"공업":.045,"업무":.055}[z]*min(1.5,demand)*infra
            if self.rng.random()<chance:
                typ=self.rng.choice(BUILDING_TYPES[z])
                self.buildings[(x,y)]={"type":typ,"level":1,"age":0}
                self.last_month_built.append(typ)
                self.recalc()
        # 불황 또는 인프라 부족 시 건물 쇠퇴/폐업
        if self.budget<-300 or infra<.55 or self.unemployment>18:
            candidates=[p for p,b in self.buildings.items() if p!=self.landmark]
            if candidates and self.rng.random()<.10:
                p=self.rng.choice(candidates); del self.buildings[p]
                self.events.append(f"{self.year}년 {self.month}월: {p} 위치의 건물이 경영 악화로 폐업했습니다.")
        self.recalc()
        warnings=[]
        if self.power_ratio<.95: warnings.append("전력 공급 부족: 발전·변전 시설을 확충하세요.")
        if self.water_ratio<.95: warnings.append("수도 공급 부족: 정수장을 추가 건설하세요.")
        if self.sewage_ratio<.95: warnings.append("하수 처리 용량 부족: 하수처리장을 확충하세요.")
        if self.health_ratio<.8: warnings.append("의료 수용 능력이 부족합니다.")
        if self.school_ratio<.8: warnings.append("교육시설 수용 능력이 부족합니다.")
        if self.police_ratio<.8: warnings.append("치안 서비스가 부족합니다.")
        if self.congestion>1: warnings.append("도로 혼잡이 심각합니다. 도로·버스정류장을 확충하세요.")
        if self.budget<0: warnings.append("시 재정이 적자입니다. 세입과 지출을 점검하세요.")
        if self.last_month_built: warnings.append("신규 건물: "+", ".join(self.last_month_built))
        if not warnings: warnings=["도시 운영이 대체로 안정적입니다."]
        self.events=warnings[:8]
        self.record_history()

    def record_history(self):
        for k,v in [("인구",self.population),("GDP",self.gdp),("예산",self.budget),("행복도",self.happiness),
                    ("혼잡도",self.congestion*100),("오염도",self.pollution),("실업률",self.unemployment)]:
            self.history[k].append(float(v))
            if len(self.history[k])>48:self.history[k].pop(0)

    def serialize(self):
        return {"seed":self.seed,"year":self.year,"month":self.month,
            "scalars":{k:getattr(self,k) for k in ["population","gdp","budget","unemployment","happiness","pollution","crime",
                "education_level","land_value","tax","corporate_tax","welfare","education_budget","health_budget",
                "transport_budget","environment_budget","safety_budget","transit_subsidy","congestion_fee"]},
            "grid":self.grid,"roads":[list(p) for p in self.roads],
            "buildings":[[x,y,b] for (x,y),b in self.buildings.items()],
            "facilities":[[x,y,f] for (x,y),f in self.facilities.items()],
            "history":dict(self.history),"events":self.events}

    @classmethod
    def from_data(cls,d):
        c=cls(d.get("seed",23)); c.year=d["year"];c.month=d["month"]
        for k,v in d["scalars"].items():setattr(c,k,v)
        c.grid=d["grid"];c.roads={tuple(p) for p in d["roads"]}
        c.buildings={(x,y):b for x,y,b in d["buildings"]}
        c.facilities={(x,y):f for x,y,f in d["facilities"]}
        c.history=defaultdict(list,{k:v for k,v in d.get("history",{}).items()})
        c.events=d.get("events",[])
        c.recalc();return c




st.set_page_config(page_title="효원시 운영 시뮬레이터", page_icon="🏙️", layout="wide")
st.markdown("""
<style>
.stApp {background:#11141d;color:#f3f4f6}
[data-testid="stSidebar"] {background:#202530}
div[data-testid="stMetric"] {background:#202530;border:1px solid #343b49;padding:12px 14px;border-radius:10px}
div[data-testid="stMetric"] label {color:#d4d9e2}
.stTabs [data-baseweb="tab-list"] {gap:8px}
.stTabs [data-baseweb="tab"] {background:#202530;border-radius:7px 7px 0 0;padding:10px 18px}
div.stButton > button {border-radius:8px;font-weight:650}
.small-note {color:#aab3c2;font-size:0.86rem}
.event-card {background:#242b39;border:1px solid #56657c;border-left:5px solid #f2b84b;padding:14px;border-radius:10px}
</style>
""", unsafe_allow_html=True)

if "city" not in st.session_state: st.session_state.city=City()
if "year_turn" not in st.session_state: st.session_state.year_turn=0
if "pending_event" not in st.session_state: st.session_state.pending_event=None
if "history_yearly" not in st.session_state: st.session_state.history_yearly=[]
if "election_result" not in st.session_state: st.session_state.election_result=None
if "game_over" not in st.session_state: st.session_state.game_over=False
if "support" not in st.session_state: st.session_state.support=58.0
if "last_stats" not in st.session_state: st.session_state.last_stats={}
city=st.session_state.city

def snapshot():
    city.recalc()
    return {"연도":city.year,"인구":city.population,"GDP":city.gdp,"재정":city.budget,
            "행복도":city.happiness,"환경오염":city.pollution,"실업률":city.unemployment,
            "혼잡도":city.congestion*100,"물가":max(70,100+(city.gdp/1850-1)*9+(city.pollution-28)*.12)}

def choose_event(c):
    pool=[
      {"id":"festival","title":"효원시 시계탑 축제 개최 제안","desc":"관광협회가 시계탑 광장을 중심으로 대규모 축제를 열자고 제안했습니다. 관광객과 상권 활성화가 기대되지만 비용이 듭니다.","choices":[("개최한다","축제 예산 18억을 지출하고 행복도와 방문객을 높입니다."),("규모를 줄여 개최","8억을 지출하고 효과를 일부 얻습니다."),("개최하지 않는다","재정 지출은 없지만 기회를 놓칩니다.")]},
      {"id":"recession","title":"글로벌 경기 침체","desc":"해외 수요 위축으로 수출 기업의 매출이 감소할 전망입니다. 고용과 세수가 악화될 수 있습니다.","choices":[("긴급 기업 지원","25억을 투입해 충격을 줄입니다."),("시장에 맡긴다","재정 지출은 없지만 경기 충격을 감수합니다.")]},
      {"id":"epidemic","title":"전염병 유행","desc":"감염병이 확산 조짐을 보이고 있습니다. 의료 대응과 시민 이동에 대한 결정이 필요합니다.","choices":[("방역·의료 예산 확대","20억을 투입해 피해를 줄입니다."),("취약계층 중심 대응","8억을 투입해 피해를 일부 완화합니다."),("별도 대응하지 않는다","재정은 보존하지만 시민 행복도와 경제가 악화됩니다.")]},
      {"id":"factory","title":"대기업 공장 유치 제안","desc":"대기업이 효원시에 생산시설을 세우고 싶다는 의향을 밝혔습니다. 일자리와 세수 증가가 기대되나 환경 부담이 따릅니다.","choices":[("유치 승인","초기 지원금 30억을 지출하고 고용·GDP가 증가하지만 오염도도 상승합니다."),("환경 기준 강화 후 승인","45억을 지출하고 경제 효과는 작지만 환경 부담을 줄입니다."),("유치 거절","환경 부담은 없지만 투자 기회를 포기합니다.")]},
    ]
    # Condition-aware weighted random events
    weights=[1.0, 1.4 if c.gdp<1800 or c.unemployment>8 else .65,
             1.5 if c.health_ratio<.9 else .55,
             1.3 if c.unemployment>7 else .75]
    return random.choices(pool,weights=weights,k=1)[0]

def apply_event(event_id,choice):
    c=city
    if event_id=="festival":
        if choice==0: c.budget-=18; c.happiness=min(100,c.happiness+5); c.gdp+=22; c.monthly_visitors+=3500
        elif choice==1: c.budget-=8; c.happiness=min(100,c.happiness+2.5); c.gdp+=10; c.monthly_visitors+=1500
    elif event_id=="recession":
        if choice==0: c.budget-=25; c.gdp=max(100,c.gdp-12); c.unemployment=max(2,c.unemployment-.8)
        else: c.gdp=max(100,c.gdp-35); c.unemployment=min(24,c.unemployment+1.8); c.happiness-=2
    elif event_id=="epidemic":
        if choice==0: c.budget-=20; c.happiness-=.5; c.unemployment+=.3
        elif choice==1: c.budget-=8; c.happiness-=2; c.unemployment+=.8
        else: c.happiness-=6; c.unemployment+=2.2; c.gdp=max(100,c.gdp-28)
    elif event_id=="factory":
        if choice==0: c.budget-=30; c.gdp+=65; c.unemployment=max(2,c.unemployment-2); c.pollution=min(100,c.pollution+8)
        elif choice==1: c.budget-=45; c.gdp+=42; c.unemployment=max(2,c.unemployment-1.3); c.pollution=min(100,c.pollution+3)
    c.happiness=max(0,min(100,c.happiness)); c.unemployment=max(2,min(24,c.unemployment))
    c.recalc()
    st.session_state.pending_event=None
    st.session_state.history_yearly.append(snapshot())

def advance_year():
    if st.session_state.game_over or st.session_state.pending_event: return
    for _ in range(12): city.tick()
    st.session_state.year_turn+=1
    # A full turn is one year. The monthly model advances 12 times.
    city.recalc()
    # Election every four turns
    if st.session_state.year_turn % 4 == 0:
        support=max(0,min(100, 35+city.happiness*.48+(city.budget>0)*8-city.unemployment*.9-city.pollution*.08))
        st.session_state.support=support
        if support>=50 and city.budget>-500 and city.happiness>=40:
            st.session_state.election_result={"won":True,"support":support,"year":city.year}
        else:
            st.session_state.election_result={"won":False,"support":support,"year":city.year}
            st.session_state.game_over=True
    st.session_state.last_stats=snapshot()
    st.session_state.history_yearly.append(st.session_state.last_stats.copy())
    # One random event every year, unless an election result needs attention first.
    if not st.session_state.game_over and st.session_state.year_turn % 4 != 0 and random.random()<0.72:
        st.session_state.pending_event=choose_event(city)

# Sidebar: always-visible controls and policy levers
with st.sidebar:
    st.markdown("# 효원시 운영 시뮬레이터")
    st.markdown(f"**현재: {city.year}년 ({st.session_state.year_turn}년차)**")
    if st.button("▶ NEXT TURN  [1년 진행]",type="primary",use_container_width=True,disabled=st.session_state.game_over or st.session_state.pending_event is not None):
        advance_year(); st.rerun()
    if st.button("↻ 도시 초기화",use_container_width=True):
        for key in ["city","year_turn","pending_event","history_yearly","election_result","game_over","support","last_stats"]:
            st.session_state.pop(key,None)
        st.rerun()
    st.divider()
    st.subheader("정책 관리 패널")
    city.tax=st.slider("소득세율",0,30,int(city.tax),1)
    city.corporate_tax=st.slider("법인세율",0,40,int(city.corporate_tax),1)
    city.welfare=st.slider("복지 예산",0,100,int(city.welfare),1)
    city.education_budget=st.slider("교육 예산",0,100,int(city.education_budget),1)
    city.transport_budget=st.slider("교통 예산",0,100,int(city.transport_budget),1)
    city.environment_budget=st.slider("환경 예산",0,100,int(city.environment_budget),1)
    city.health_budget=st.slider("의료 예산",0,100,int(city.health_budget),1)
    city.safety_budget=st.slider("치안·안전 예산",0,100,int(city.safety_budget),1)
    city.transit_subsidy=st.slider("대중교통 지원",0,100,int(city.transit_subsidy),1)
    city.recalc()
    st.divider()
    st.caption("정책은 다음 연도부터 재정·인구·도시 서비스에 반영됩니다.")
    st.download_button("💾 도시 저장 (JSON)",json.dumps(city.serialize(),ensure_ascii=False,indent=2),
        "hyowon_city_save.json","application/json",use_container_width=True)
    upload=st.file_uploader("저장 파일 불러오기",type=["json"])
    if upload and st.button("저장 데이터 적용",use_container_width=True):
        try: st.session_state.city=City.from_data(json.load(upload)); st.rerun()
        except Exception as e: st.error(f"불러오기 실패: {e}")

# Header metrics with deltas
city.recalc()
previous=st.session_state.last_stats
st.title("🏙️ 효원시")
st.caption("도시의 성장과 시민의 삶을 함께 관리하는 도시 운영 시뮬레이터")
k=st.columns(5)
k[0].metric("현재 연도",f"{city.year}년",f"{st.session_state.year_turn}년차")
k[1].metric("총인구",f"{city.population:,.0f}명",
    f"{city.population-previous.get('인구',city.population):+,.0f}명" if previous else None)
k[2].metric("재정 수지",f"{city.budget:,.1f}억",
    f"{city.monthly_balance*12:+.1f}억/년")
k[3].metric("시민 행복도",f"{city.happiness:.1f}%",
    f"{city.happiness-previous.get('행복도',city.happiness):+.1f}%p" if previous else None)
k[4].metric("환경오염도",f"{city.pollution:.1f}%",
    f"{city.pollution-previous.get('환경오염',city.pollution):+.1f}%p" if previous else None)

# Pending random event takes precedence and requires a mayoral decision.
if st.session_state.pending_event:
    ev=st.session_state.pending_event
    st.markdown(f"""<div class="event-card"><h3>⚠️ 돌발 이벤트: {ev['title']}</h3><p>{ev['desc']}</p></div>""",unsafe_allow_html=True)
    choices=ev["choices"]
    cols=st.columns(len(choices))
    for i,(label,desc) in enumerate(choices):
        with cols[i]:
            st.markdown(f"**{label}**")
            st.caption(desc)
            if st.button(f"{label} 선택",key=f"event_{ev['id']}_{i}",use_container_width=True):
                apply_event(ev["id"],i); st.rerun()
if st.session_state.election_result:
    er=st.session_state.election_result
    if er["won"]:
        st.success(f"🗳️ {er['year']}년 지방선거에서 연임에 성공했습니다. 시장 지지율 {er['support']:.1f}%")
    else:
        st.error(f"🗳️ {er['year']}년 지방선거에서 낙선했습니다. 시장 지지율 {er['support']:.1f}% · 시뮬레이션 종료")
    if st.button("선거 결과 확인"):
        st.session_state.election_result=None; st.rerun()
if st.session_state.game_over:
    st.warning("시장이 교체되어 게임이 종료되었습니다. 초기화 후 다시 도전할 수 있습니다.")

# Four main tabs: map, stats, analyst, future scenarios
tab_map,tab_stats,tab_ai,tab_future=st.tabs(["🗺️ 효원시 지도","📈 경제 & 도시 통계","🤖 AI 도시 분석가","🔮 미래 시나리오 비교"])

with tab_map:
    st.subheader("효원시 도시 전경")

    # Restore city-planning tools that were present in the earlier desktop demo.
    with st.expander("🛠️ 도시 건설·정비 도구", expanded=True):
        st.caption("좌표를 선택한 뒤 용도지역 지정, 도로 건설, 기반시설 건설 또는 철거를 실행할 수 있습니다.")
        with st.form("city_build_tools"):
            sel_a, sel_b, sel_c = st.columns([1, 1, 2])
            with sel_a:
                edit_x = st.number_input("X 좌표", min_value=0, max_value=MAP_W-1, value=0, step=1, key="edit_x")
            with sel_b:
                edit_y = st.number_input("Y 좌표", min_value=0, max_value=MAP_H-1, value=0, step=1, key="edit_y")
            with sel_c:
                edit_action = st.selectbox("작업 종류", ["용도지역 지정", "도로 건설", "기반시설 건설", "선택 위치 철거"], key="edit_action")
            opt_a, opt_b = st.columns(2)
            with opt_a:
                edit_zone = st.selectbox("용도지역", ["주거", "상업", "공업", "업무", "녹지", "미지정"], key="edit_zone")
            with opt_b:
                edit_facility = st.selectbox("기반시설 종류", list(FACILITIES.keys()), key="edit_facility")
            submitted = st.form_submit_button("선택한 작업 실행", type="primary", use_container_width=True)
        if submitted:
            ex, ey = int(edit_x), int(edit_y)
            if edit_action == "용도지역 지정":
                ok, msg = city.zone_at(ex, ey, edit_zone)
            elif edit_action == "도로 건설":
                ok, msg = city.build_road(ex, ey)
            elif edit_action == "기반시설 건설":
                ok, msg = city.build_facility(ex, ey, edit_facility)
            else:
                ok, msg = city.demolish(ex, ey)
            city.recalc()
            if ok:
                st.success(msg)
            else:
                st.error(msg)
            st.rerun()

    st.caption("도로는 1개 미니 블록, 건축물·기반시설은 2×2 미니 블록(4개)으로 표시합니다.")
    view=st.radio("지도 보기",["기본 구역","교통 혼잡도","전력망","치안"],horizontal=True,label_visibility="collapsed")
    # Each original land parcel is displayed as a 2x2 block grid (four mini-blocks).
    # A road is a single mini-block; ordinary developed parcels occupy four mini-blocks.
    palette={"미지정":0,"주거":1,"상업":2,"공업":3,"업무":4,"녹지":5,"도로":6,
             "building":7,"facility":8,"landmark":9}
    matrix=[]
    labels=[]
    for y in range(MAP_H):
        row=[]; labrow=[]
        for sy in range(2):
            for x in range(MAP_W):
                zone=city.grid[y][x]
                for sx in range(2):
                    v=palette.get(zone,0); label=zone
                    if (x,y)==city.landmark: v=9; label="효원시 시계탑 광장"
                    elif (x,y) in city.facilities: v=8; label=city.facilities[(x,y)]
                    elif (x,y) in city.buildings: v=7; label=city.buildings[(x,y)]["type"]
                    elif (x,y) in city.roads:
                        # A road is exactly one mini-block. The other three mini-blocks
                        # are shown as vacant land because the road tile has no saved underlay zone.
                        if sx==0 and sy==0:
                            v=6; label="도로"
                        else:
                            v=0; label="도로 주변 빈 땅"
                    if view=="교통 혼잡도" and v not in (6,9): v=2 if city.congestion>1 else 1
                    elif view=="전력망" and v not in (6,9): v=7 if city.power_ratio<.95 else 5
                    elif view=="치안" and v not in (6,9): v=3 if city.police_ratio<.8 else 5
                    row.append(v); labrow.append(label)
            matrix.append(row); labels.append(labrow)
    colors=["#9ca3af","#7ebc79","#e8bf5b","#a0a0a0","#78a9d8","#4f9a68","#596574","#4f6f93","#cf8d70","#d6b47b"]
    fig=go.Figure(data=go.Heatmap(z=matrix,colorscale=[[i/9,c] for i,c in enumerate(colors)],
        zmin=0,zmax=9,showscale=False,hovertemplate="구역/시설: %{text}<extra></extra>",text=labels,
        xgap=1,ygap=1))
    # The clock tower is a permanent architectural landmark, not a generic map tile.
    # Its twin asymmetric vertical fins, central clock body and curved plaza base echo
    # the user's reference design. Shapes are layered over the 2x2 landmark parcel.
    lx, ly = city.landmark[0]*2 + 0.5, city.landmark[1]*2 + 0.5
    # Broad oval plaza / plinth
    fig.add_shape(type="circle", x0=lx-2.0, y0=ly-0.35, x1=lx+2.0, y1=ly+1.45,
                  fillcolor="#9a8063", line=dict(color="#d5bc91", width=2))
    fig.add_shape(type="circle", x0=lx-1.55, y0=ly-0.18, x1=lx+1.55, y1=ly+1.10,
                  fillcolor="#c4a77c", line=dict(color="#ead4a9", width=1))
    # Main tower shaft
    fig.add_shape(type="rect", x0=lx-0.82, y0=ly-4.5, x1=lx+0.82, y1=ly+0.45,
                  fillcolor="#b9976b", line=dict(color="#5d4937", width=2))
    # Dark vertical ribs
    for dx in [-0.62,-0.36,0.36,0.62]:
        fig.add_shape(type="line", x0=lx+dx, y0=ly-4.35, x1=lx+dx, y1=ly+0.28,
                      line=dict(color="#6d5945", width=1))
    # Two tall, asymmetrical pointed structures
    fig.add_shape(type="path",
        path=f"M {lx-1.02},{ly-4.35} L {lx-0.96},{ly-7.3} L {lx-0.48},{ly-8.2} L {lx-0.12},{ly-4.35} Z",
        fillcolor="#65594e", line=dict(color="#d2b88d", width=2))
    fig.add_shape(type="path",
        path=f"M {lx+0.12},{ly-4.35} L {lx+0.48},{ly-8.8} L {lx+0.98},{ly-7.7} L {lx+1.02},{ly-4.35} Z",
        fillcolor="#4f4b47", line=dict(color="#d2b88d", width=2))
    # Square clock chamber between the vertical forms
    fig.add_shape(type="rect", x0=lx-0.72, y0=ly-5.25, x1=lx+0.72, y1=ly-3.85,
                  fillcolor="#d6bd91", line=dict(color="#594633", width=2))
    fig.add_shape(type="rect", x0=lx-0.48, y0=ly-5.02, x1=lx+0.48, y1=ly-4.08,
                  fillcolor="#f3e4bf", line=dict(color="#594633", width=1))
    fig.add_annotation(x=lx, y=ly-4.55, text="◷", showarrow=False,
                       font=dict(size=25, color="#463a2e"))
    fig.add_annotation(x=lx, y=ly+1.55, text="효원시 시계탑 광장",
                       showarrow=False, font=dict(size=11, color="#f4dfb8"))
    # Landmark visual feedback: pollution haze and prosperity glow.
    if city.pollution>55:
        fig.add_shape(type="rect",x0=city.landmark[0]*2-2,y0=city.landmark[1]*2-2,
                      x1=city.landmark[0]*2+3,y1=city.landmark[1]*2+3,
                      fillcolor="rgba(170,170,170,0.28)",line=dict(width=0))
    if city.budget>0 and city.happiness>=70:
        fig.add_annotation(x=city.landmark[0]*2+0.5,y=city.landmark[1]*2+0.5,text="✨ 분수·야간 조명",
                           showarrow=False,font=dict(color="#ffe28a",size=12))
    fig.update_layout(height=650,margin=dict(l=0,r=0,t=5,b=0),paper_bgcolor="#11141d",
        plot_bgcolor="#11141d",xaxis=dict(visible=False,scaleanchor="y"),yaxis=dict(visible=False,autorange="reversed",range=[MAP_H*2+1,-2]))
    st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    st.caption("각 기존 토지를 2×2 미니 블록으로 표시합니다. 도로는 1블록, 건물·시설은 4블록 크기로 표현하는 축척입니다. 🕰️ 중앙 랜드마크의 광장 연출은 오염·재정·행복도에 따라 달라집니다.")
    st.markdown("**이번 연도 주요 소식**")
    for item in city.events[:5]: st.write("• "+item)
    if city.monthly_visitors: st.caption(f"시계탑 방문객 포함 월간 방문객 추정: {city.monthly_visitors:,}명")

with tab_stats:
    st.subheader("경제 및 도시 지표")
    stats=snapshot()
    a,b,c=st.columns(3)
    a.metric("GDP",f"{city.gdp:,.1f}억 원")
    b.metric("실업률",f"{city.unemployment:.1f}%")
    c.metric("물가 지수",f"{stats['물가']:.1f}")
    st.markdown("**구역별 건물 현황**")
    bcounts=city.building_counts
    df=pd.DataFrame({"용도지역":["주거","상업","공업","업무"],
        "건물 수":[bcounts["주거"],bcounts["상업"],bcounts["공업"],bcounts["업무"]]})
    st.plotly_chart(px.bar(df,x="용도지역",y="건물 수",color="용도지역",title="현재 용도별 건물 수"),use_container_width=True)
    if st.session_state.history_yearly:
        h=pd.DataFrame(st.session_state.history_yearly)
        st.plotly_chart(px.line(h,x="연도",y=["인구","GDP"],title="연도별 인구 및 GDP 추이"),use_container_width=True)
        st.plotly_chart(px.line(h,x="연도",y=["행복도","환경오염","실업률"],title="삶의 질 및 도시 위험 지표"),use_container_width=True)
    else: st.info("NEXT TURN을 눌러 연도를 진행하면 추이 그래프가 쌓입니다.")
    st.markdown("**8대 기반시설 충족률**")
    infra=[("전력",city.power_ratio),("수도",city.water_ratio),("하수",city.sewage_ratio),
           ("의료",city.health_ratio),("교육",city.school_ratio),("치안",city.police_ratio)]
    ic=st.columns(3)
    for i,(name,val) in enumerate(infra):
        ic[i%3].metric(name,f"{val*100:.1f}%")

with tab_ai:
    st.subheader("AI 수석 보좌관 브리핑")
    st.caption("현재 버전은 도시 지표에 기반한 규칙형 분석가입니다. 외부 생성형 AI API를 연결한 것은 아닙니다.")
    diagnoses=[]
    if city.power_ratio<.95: diagnoses.append(("🔴 전력 공급 부족","발전소·변전소 확충 또는 공업지구 확장 속도 조절이 필요합니다."))
    if city.water_ratio<.95: diagnoses.append(("🔴 수도 공급 부족","정수장 증설을 검토하세요. 인구 증가에 앞서 공급능력을 확보하는 편이 안전합니다."))
    if city.sewage_ratio<.95: diagnoses.append(("🟠 하수 처리 부담","하수처리장 확충과 환경 예산 확대가 필요합니다."))
    if city.congestion>1: diagnoses.append(("🟠 교통 혼잡","도로 용량 확충과 버스 정류장·대중교통 지원을 함께 검토하세요."))
    if city.unemployment>9: diagnoses.append(("🟠 고용 부진","기업 유치와 직업교육을 연계하되 재정 부담을 확인하세요."))
    if city.pollution>55: diagnoses.append(("🟠 환경오염 상승","환경 예산을 높이고 공업지역 확장 속도를 조절하세요."))
    if city.budget<0: diagnoses.append(("🔴 재정 적자","세입 확대와 사업 우선순위 조정이 필요합니다. 유지비가 큰 시설의 운영 효율도 점검하세요."))
    if city.happiness<55: diagnoses.append(("🟠 시민 만족도 저하","의료·교육·교통 서비스와 복지 수준을 함께 점검하세요."))
    if not diagnoses: diagnoses.append(("🟢 도시 운영 양호","현재 주요 지표는 비교적 안정적입니다. 기반시설의 여유 용량을 유지하면서 성장 정책을 추진하세요."))
    for title,desc in diagnoses:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.write(desc)
    st.markdown("**정책 제안 우선순위**")
    priorities=[]
    if city.power_ratio<1: priorities.append("1. 전력 공급능력 확충")
    if city.congestion>0.8: priorities.append("2. 대중교통 투자 및 도로 혼잡 완화")
    if city.budget<100: priorities.append("3. 신규 사업 속도 조절과 재정 안정")
    if city.pollution>45: priorities.append("4. 환경 예산 확대")
    if not priorities: priorities=["1. 성장률과 기반시설 여유 용량을 함께 관리","2. 시계탑 광장 중심 상권과 관광 활성화"]
    for p in priorities: st.write("• "+p)

with tab_future:
    st.subheader("10년 뒤 미래 시나리오")
    st.caption("현재 정책 유지와 환경 규제 강화 대안을 단순 추세 모델로 비교한 참고용 전망입니다. 실제 예측값은 아닙니다.")
    years=list(range(city.year,city.year+11))
    def projection(growth,green_cost,emission_cut):
        pop=[];gdp=[];poll=[]
        p=float(city.population); g=float(city.gdp); e=float(city.pollution)
        for i in range(11):
            pop.append(p);gdp.append(g);poll.append(e)
            p*=1+growth
            g*=1.025-green_cost
            e=max(0,min(100,e+emission_cut))
        return pop,gdp,poll
    current=projection(.006,0,.75+city.building_counts["공업"]*.015-city.environment_budget*.003)
    green=projection(.0055,.002,-.65+city.building_counts["공업"]*.006-city.environment_budget*.004)
    scenario=[]
    for name,data in [("현재 정책 유지",current),("환경 규제 강화",green)]:
        for i,yr in enumerate(years):
            scenario.append({"연도":yr,"시나리오":name,"인구":data[0][i],"GDP":data[1][i],"환경오염":data[2][i]})
    sdf=pd.DataFrame(scenario)
    st.plotly_chart(px.line(sdf,x="연도",y="인구",color="시나리오",title="인구 전망"),use_container_width=True)
    st.plotly_chart(px.line(sdf,x="연도",y="GDP",color="시나리오",title="GDP 전망"),use_container_width=True)
    st.plotly_chart(px.line(sdf,x="연도",y="환경오염",color="시나리오",title="환경오염 전망"),use_container_width=True)
    st.info(f"10년 후 환경오염도 예상: 현 정책 {current[2][-1]:.1f} · 환경 규제 강화 {green[2][-1]:.1f}")

st.caption("효원시 운영 시뮬레이터 DEMO 3.3 · Streamlit · 시뮬레이션 모델은 교육·시연용 단순화 모델")
