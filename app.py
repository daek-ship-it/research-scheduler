{\rtf1\ansi\ansicpg1251\cocoartf2761
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx566\tx1133\tx1700\tx2267\tx2834\tx3401\tx3968\tx4535\tx5102\tx5669\tx6236\tx6803\pardirnatural\partightenfactor0

\f0\fs24 \cf0 # app.py\
# Streamlit-\uc0\u1087 \u1088 \u1080 \u1083 \u1086 \u1078 \u1077 \u1085 \u1080 \u1077 : \u1088 \u1072 \u1079 \u1074 \u1086 \u1088 \u1072 \u1095 \u1080 \u1074 \u1072 \u1077 \u1090  \u1082 \u1086 \u1088 \u1086 \u1090 \u1082 \u1080 \u1077  \u1079 \u1072 \u1084 \u1077 \u1090 \u1082 \u1080  \u1074  \u1087 \u1086 \u1095 \u1072 \u1089 \u1086 \u1074 \u1086 \u1077  \u1088 \u1072 \u1089 \u1087 \u1080 \u1089 \u1072 \u1085 \u1080 \u1077  10:00\'9619:00\
# \uc0\u1089  \u1088 \u1077 \u1072 \u1083 \u1080 \u1089 \u1090 \u1080 \u1095 \u1085 \u1099 \u1084 \u1080  \u1090 \u1072 \u1081 \u1084 \u1080 \u1085 \u1075 \u1072 \u1084 \u1080 , \u1087 \u1072 \u1091 \u1079 \u1072 \u1084 \u1080  \u1080  \'ab\u1090 \u1080 \u1087 \u1080 \u1095 \u1085 \u1099 \u1084  \u1085 \u1072 \u1073 \u1086 \u1088 \u1086 \u1084  \u1079 \u1072 \u1076 \u1072 \u1095  \u1080 \u1089 \u1089 \u1083 \u1077 \u1076 \u1086 \u1074 \u1072 \u1090 \u1077 \u1083 \u1103 \'bb.\
\
import random, re, json\
from dataclasses import dataclass, asdict\
from datetime import datetime, timedelta\
from typing import List, Dict, Tuple\
import pandas as pd\
import streamlit as st\
\
DEFAULT_START = "10:00"\
DEFAULT_END   = "19:00"\
\
# ---------- \uc0\u1052 \u1086 \u1076 \u1077 \u1083 \u1100  \u1076 \u1072 \u1085 \u1085 \u1099 \u1093  ----------\
@dataclass\
class Block:\
    start: datetime\
    end: datetime\
    title: str\
    details: str\
    source_note: str\
    kind: str  # work, break, admin\
\
    def duration_min(self) -> int:\
        return int((self.end - self.start).total_seconds() // 60)\
\
    def to_dict(self) -> Dict:\
        d = asdict(self)\
        d["start"] = self.start.strftime('%H:%M')\
        d["end"] = self.end.strftime('%H:%M')\
        d["duration_min"] = self.duration_min()\
        return d\
\
# ---------- \uc0\u1055 \u1072 \u1088 \u1089 \u1080 \u1085 \u1075  \u1080  \u1074 \u1089 \u1087 \u1086 \u1084 \u1086 \u1075 \u1072 \u1090 \u1077 \u1083 \u1100 \u1085 \u1099 \u1077  ----------\
def parse_notes(raw: str) -> List[str]:\
    if not raw:\
        return []\
    parts = re.split(r"[;\\n]+", raw)\
    notes = [p.strip(" -\'95\\t ").lower() for p in parts if p.strip()]\
    # \uc0\u1091 \u1076 \u1072 \u1083 \u1103 \u1077 \u1084  \u1076 \u1091 \u1073 \u1083 \u1080 \u1082 \u1072 \u1090 \u1099 , \u1085 \u1086  \u1089 \u1086 \u1093 \u1088 \u1072 \u1085 \u1103 \u1077 \u1084  \u1087 \u1086 \u1088 \u1103 \u1076 \u1086 \u1082 \
    seen=set(); out=[]\
    for n in notes:\
        if n not in seen:\
            out.append(n); seen.add(n)\
    return out[:8]\
\
def minutes_between(hhmm_a: str, hhmm_b: str) -> int:\
    a = datetime.strptime(hhmm_a, "%H:%M")\
    b = datetime.strptime(hhmm_b, "%H:%M")\
    if b <= a:\
        b += timedelta(days=1)\
    return int((b - a).total_seconds() // 60)\
\
def clamp_total(items: List[Tuple[str,int]], total: int, min_block: int = 10) -> List[Tuple[str,int]]:\
    """\uc0\u1055 \u1088 \u1086 \u1087 \u1086 \u1088 \u1094 \u1080 \u1086 \u1085 \u1072 \u1083 \u1100 \u1085 \u1086  \u1087 \u1086 \u1076 \u1078 \u1072 \u1090 \u1100 /\u1088 \u1072 \u1089 \u1090 \u1103 \u1085 \u1091 \u1090 \u1100  \u1076 \u1083 \u1080 \u1090 \u1077 \u1083 \u1100 \u1085 \u1086 \u1089 \u1090 \u1080  \u1076 \u1086  total \u1084 \u1080 \u1085 \u1091 \u1090  (\u1084 \u1080 \u1085 \u1080 \u1084 \u1091 \u1084  min_block \u1085 \u1072  \u1101 \u1083 \u1077 \u1084 \u1077 \u1085 \u1090 )."""\
    base = sum(d for _,d in items) or 1\
    scale = total / base\
    sized = [(t, max(min_block, int(round(d*scale)))) for t,d in items]\
    diff = total - sum(d for _,d in sized)\
    i = 0\
    while diff != 0 and sized:\
        t, d = sized[i]\
        new_d = d + (1 if diff>0 else -1)\
        if new_d >= min_block:\
            sized[i] = (t, new_d)\
            diff += -1 if diff>0 else 1\
        i = (i+1) % len(sized)\
    return sized\
\
# ---------- \uc0\u1051 \u1086 \u1075 \u1080 \u1082 \u1072  \u1088 \u1072 \u1079 \u1074 \u1086 \u1088 \u1072 \u1095 \u1080 \u1074 \u1072 \u1085 \u1080 \u1103  ----------\
def guess_weight(note: str) -> int:\
    w = 1 + len(note.split())//3\
    if any(k in note for k in ["\uc0\u1086 \u1090 \u1095 \u1105 \u1090 ","report","\u1087 \u1088 \u1077 \u1079 \u1077 \u1085 \u1090 \u1072 \u1094 ","\u1076 \u1077 \u1082 ","slides","deck"]): w += 2\
    if any(k in note for k in ["\uc0\u1089 \u1086 \u1079 \u1074 \u1086 \u1085 ","\u1079 \u1074 \u1086 \u1085 \u1086 \u1082 ","\u1074 \u1089 \u1090 \u1088 \u1077 \u1095 ","\u1080 \u1085 \u1090 \u1077 \u1088 \u1074 \u1100 \u1102 ","call","sync"]): w += 1\
    if any(k in note for k in ["\uc0\u1076 \u1072 \u1085 \u1085 ","sql","python","\u1086 \u1095 \u1080 \u1089 \u1090 ","\u1087 \u1072 \u1088 \u1089 ","analysis","\u1084 \u1086 \u1076 \u1077 \u1083 \u1100 ","\u1082 \u1086 \u1076 \u1080 \u1088 "]): w += 1\
    return max(1, w)\
\
def lifecycle_subtasks(note: str) -> List[Tuple[str,int,str]]:\
    """\
    \uc0\u1042 \u1086 \u1079 \u1074 \u1088 \u1072 \u1097 \u1072 \u1077 \u1090  \u1089 \u1087 \u1080 \u1089 \u1086 \u1082  (title, baseline_minutes, kind)\
    kind: work|admin\
    """\
    base: List[Tuple[str,int,str]] = [\
        ("\uc0\u1055 \u1083 \u1072 \u1085 \u1080 \u1088 \u1086 \u1074 \u1072 \u1085 \u1080 \u1077  \u1080  \u1088 \u1072 \u1079 \u1073 \u1080 \u1077 \u1085 \u1080 \u1077  \u1079 \u1072 \u1076 \u1072 \u1095 \u1080 ", 20, "work"),\
        ("\uc0\u1055 \u1086 \u1076 \u1075 \u1086 \u1090 \u1086 \u1074 \u1082 \u1072  \u1084 \u1072 \u1090 \u1077 \u1088 \u1080 \u1072 \u1083 \u1086 \u1074 /\u1089 \u1088 \u1077 \u1076 \u1099 ", 20, "work"),\
    ]\
    if any(k in note for k in ["\uc0\u1089 \u1086 \u1079 \u1074 \u1086 \u1085 ","\u1074 \u1089 \u1090 \u1088 \u1077 \u1095 ","call","sync","\u1080 \u1085 \u1090 \u1077 \u1088 \u1074 \u1100 \u1102 "]):\
        base += [("\uc0\u1057 \u1086 \u1079 \u1074 \u1086 \u1085 /\u1074 \u1089 \u1090 \u1088 \u1077 \u1095 \u1072  \u1087 \u1086  \u1090 \u1077 \u1084 \u1077 ", 40, "work"),\
                 ("\uc0\u1060 \u1080 \u1082 \u1089 \u1072 \u1094 \u1080 \u1103  \u1076 \u1086 \u1075 \u1086 \u1074 \u1086 \u1088 \u1105 \u1085 \u1085 \u1086 \u1089 \u1090 \u1077 \u1081 ", 15, "admin")]\
    if any(k in note for k in ["\uc0\u1086 \u1090 \u1095 \u1105 \u1090 ","report","\u1087 \u1088 \u1077 \u1079 \u1077 \u1085 \u1090 \u1072 \u1094 ","slides","deck"]):\
        base += [("\uc0\u1063 \u1077 \u1088 \u1085 \u1086 \u1074 \u1080 \u1082  \u1089 \u1090 \u1088 \u1091 \u1082 \u1090 \u1091 \u1088 \u1099  \u1086 \u1090 \u1095 \u1105 \u1090 \u1072 /\u1089 \u1083 \u1072 \u1081 \u1076 \u1086 \u1074 ", 50, "work"),\
                 ("\uc0\u1053 \u1072 \u1087 \u1086 \u1083 \u1085 \u1077 \u1085 \u1080 \u1077  \u1082 \u1083 \u1102 \u1095 \u1077 \u1074 \u1099 \u1084 \u1080  \u1074 \u1099 \u1074 \u1086 \u1076 \u1072 \u1084 \u1080 ", 50, "work"),\
                 ("\uc0\u1042 \u1099 \u1095 \u1080 \u1090 \u1082 \u1072  \u1080  \u1092 \u1086 \u1088 \u1084 \u1072 \u1090 \u1080 \u1088 \u1086 \u1074 \u1072 \u1085 \u1080 \u1077 ", 35, "work"),\
                 ("\uc0\u1054 \u1090 \u1087 \u1088 \u1072 \u1074 \u1082 \u1072  \u1080  \u1089 \u1086 \u1087 \u1088 \u1086 \u1074 \u1086 \u1076 \u1080 \u1090 \u1077 \u1083 \u1100 \u1085 \u1086 \u1077  \u1087 \u1080 \u1089 \u1100 \u1084 \u1086 ", 15, "admin")]\
    if any(k in note for k in ["\uc0\u1072 \u1085 \u1072 \u1083 \u1080 \u1079 ","analysis","\u1084 \u1086 \u1076 \u1077 \u1083 \u1100 ","\u1088 \u1077 \u1075 \u1088 \u1077 \u1089 \u1089 ","\u1082 \u1083 \u1072 \u1089 \u1090 \u1077 \u1088 ","sql","python","\u1076 \u1072 \u1085 \u1085 ","\u1086 \u1095 \u1080 \u1089 \u1090 ","\u1087 \u1072 \u1088 \u1089 ","\u1082 \u1086 \u1076 \u1080 \u1088 "]):\
        base += [("\uc0\u1057 \u1073 \u1086 \u1088 /\u1086 \u1095 \u1080 \u1089 \u1090 \u1082 \u1072  \u1076 \u1072 \u1085 \u1085 \u1099 \u1093 ", 50, "work"),\
                 ("\uc0\u1040 \u1085 \u1072 \u1083 \u1080 \u1090 \u1080 \u1082 \u1072 /\u1079 \u1072 \u1087 \u1091 \u1089 \u1082  \u1089 \u1082 \u1088 \u1080 \u1087 \u1090 \u1086 \u1074 ", 60, "work"),\
                 ("\uc0\u1055 \u1088 \u1086 \u1074 \u1077 \u1088 \u1082 \u1072  \u1075 \u1080 \u1087 \u1086 \u1090 \u1077 \u1079  \u1080  \u1084 \u1077 \u1090 \u1088 \u1080 \u1082 ", 45, "work"),\
                 ("\uc0\u1050 \u1086 \u1088 \u1086 \u1090 \u1082 \u1072 \u1103  \u1089 \u1074 \u1086 \u1076 \u1082 \u1072  \u1088 \u1077 \u1079 \u1091 \u1083 \u1100 \u1090 \u1072 \u1090 \u1086 \u1074 ", 25, "admin")]\
    if len(base) <= 2:\
        base += [("\uc0\u1055 \u1088 \u1086 \u1088 \u1072 \u1073 \u1086 \u1090 \u1082 \u1072  \u1095 \u1077 \u1088 \u1085 \u1086 \u1074 \u1080 \u1082 \u1072 ", 60, "work"),\
                 ("\uc0\u1044 \u1086 \u1088 \u1072 \u1073 \u1086 \u1090 \u1082 \u1072 /\u1087 \u1086 \u1083 \u1080 \u1088 \u1086 \u1074 \u1082 \u1072 ", 45, "work"),\
                 ("\uc0\u1060 \u1080 \u1082 \u1089 \u1072 \u1094 \u1080 \u1103  \u1088 \u1077 \u1079 \u1091 \u1083 \u1100 \u1090 \u1072 \u1090 \u1072  (\u1079 \u1072 \u1084 \u1077 \u1090 \u1082 \u1080 /\u1090 \u1080 \u1082 \u1077 \u1090 )", 20, "admin")]\
    return base\
\
def typical_researcher_tasks() -> List[str]:\
    return [\
        "\uc0\u1087 \u1083 \u1072 \u1085  \u1076 \u1085 \u1103  \u1080  \u1087 \u1088 \u1080 \u1086 \u1088 \u1080 \u1090 \u1080 \u1079 \u1072 \u1094 \u1080 \u1103 ",\
        "\uc0\u1087 \u1080 \u1089 \u1100 \u1084 \u1072  \u1082 \u1083 \u1080 \u1077 \u1085 \u1090 \u1091 /\u1087 \u1086 \u1076 \u1088 \u1103 \u1076 \u1095 \u1080 \u1082 \u1072 \u1084 ",\
        "\uc0\u1087 \u1086 \u1083 \u1077 \u1074 \u1099 \u1077  \u1089 \u1090 \u1072 \u1090 \u1091 \u1089 \u1099 /\u1085 \u1072 \u1073 \u1086 \u1088  \u1088 \u1077 \u1089 \u1087 \u1086 \u1085 \u1076 \u1077 \u1085 \u1090 \u1086 \u1074 ",\
        "\uc0\u1087 \u1088 \u1086 \u1074 \u1077 \u1088 \u1082 \u1072  \u1075 \u1080 \u1076 \u1072  \u1080 \u1085 \u1090 \u1077 \u1088 \u1074 \u1100 \u1102  / \u1082 \u1086 \u1088 \u1088 \u1077 \u1082 \u1090 \u1080 \u1088 \u1086 \u1074 \u1082 \u1080  \u1080 \u1085 \u1089 \u1090 \u1088 \u1091 \u1084 \u1077 \u1085 \u1090 \u1072 \u1088 \u1080 \u1103 ",\
        "\uc0\u1087 \u1088 \u1086 \u1074 \u1077 \u1076 \u1077 \u1085 \u1080 \u1077  \u1080 \u1085 \u1090 \u1077 \u1088 \u1074 \u1100 \u1102 /\u1089 \u1086 \u1079 \u1074 \u1086 \u1085  \u1089  \u1088 \u1077 \u1089 \u1087 \u1086 \u1085 \u1076 \u1077 \u1085 \u1090 \u1086 \u1084 ",\
        "\uc0\u1090 \u1088 \u1072 \u1085 \u1089 \u1082 \u1088 \u1080 \u1073 \u1072 \u1094 \u1080 \u1103 /\u1072 \u1085 \u1085 \u1086 \u1090 \u1072 \u1094 \u1080 \u1103  \u1079 \u1072 \u1084 \u1077 \u1090 \u1086 \u1082 ",\
        "\uc0\u1082 \u1086 \u1076 \u1080 \u1088 \u1086 \u1074 \u1072 \u1085 \u1080 \u1077  \u1076 \u1072 \u1085 \u1085 \u1099 \u1093  (\u1084 \u1072 \u1090 \u1088 \u1080 \u1094 \u1072  \u1082 \u1086 \u1076 \u1086 \u1074 )",\
        "\uc0\u1072 \u1085 \u1072 \u1083 \u1080 \u1079 : \u1075 \u1088 \u1091 \u1087 \u1087 \u1080 \u1088 \u1086 \u1074 \u1082 \u1072  \u1080 \u1085 \u1089 \u1072 \u1081 \u1090 \u1086 \u1074 , \u1094 \u1080 \u1090 \u1072 \u1090 \u1099 ",\
        "\uc0\u1087 \u1086 \u1076 \u1075 \u1086 \u1090 \u1086 \u1074 \u1082 \u1072  \u1089 \u1083 \u1072 \u1081 \u1076 \u1086 \u1074  \u1080 \u1089 \u1093 \u1086 \u1076 \u1085 \u1099 \u1093  \u1085 \u1072 \u1093 \u1086 \u1076 \u1086 \u1082 ",\
        "\uc0\u1086 \u1073 \u1089 \u1091 \u1078 \u1076 \u1077 \u1085 \u1080 \u1077  \u1089  \u1082 \u1086 \u1084 \u1072 \u1085 \u1076 \u1086 \u1081  / \u1074 \u1085 \u1091 \u1090 \u1088 \u1077 \u1085 \u1085 \u1080 \u1081  \u1089 \u1080 \u1085 \u1082 ",\
        "\uc0\u1086 \u1092 \u1086 \u1088 \u1084 \u1083 \u1077 \u1085 \u1080 \u1077  \u1090 \u1080 \u1082 \u1077 \u1090 \u1086 \u1074 , \u1083 \u1086 \u1075 \u1080 \u1088 \u1086 \u1074 \u1072 \u1085 \u1080 \u1077  \u1087 \u1088 \u1086 \u1075 \u1088 \u1077 \u1089 \u1089 \u1072 ",\
        "\uc0\u1085 \u1072 \u1087 \u1080 \u1089 \u1072 \u1085 \u1080 \u1077  \u1092 \u1088 \u1072 \u1075 \u1084 \u1077 \u1085 \u1090 \u1072  \u1086 \u1090 \u1095 \u1105 \u1090 \u1072 ",\
    ]\
\
def expand_notes(notes: List[str], total_minutes: int, seed: int, enrich_if_few: bool = True) -> List[Tuple[str,int,str,str]]:\
    """\
    -> \uc0\u1089 \u1087 \u1080 \u1089 \u1086 \u1082  (title, minutes, kind, source_note)\
    """\
    random.seed(seed)\
    if not notes:\
        notes = ["\uc0\u1086 \u1087 \u1077 \u1088 \u1072 \u1094 \u1080 \u1086 \u1085 \u1082 \u1072  \u1080  \u1074 \u1093 \u1086 \u1076 \u1103 \u1097 \u1080 \u1077 ", "\u1087 \u1086 \u1076 \u1076 \u1077 \u1088 \u1078 \u1082 \u1072  \u1090 \u1077 \u1082 \u1091 \u1097 \u1080 \u1093  \u1079 \u1072 \u1076 \u1072 \u1095 "]\
\
    if enrich_if_few and len(notes) == 1:\
        core = notes[0]\
        extras = [\
            f"\uc0\u1091 \u1090 \u1086 \u1095 \u1085 \u1077 \u1085 \u1080 \u1103  \u1080  \u1089 \u1086 \u1075 \u1083 \u1072 \u1089 \u1086 \u1074 \u1072 \u1085 \u1080 \u1103  \u1087 \u1086  \'ab\{core\}\'bb",\
            f"\uc0\u1076 \u1086 \u1082 \u1091 \u1084 \u1077 \u1085 \u1090 \u1080 \u1088 \u1086 \u1074 \u1072 \u1085 \u1080 \u1077  \u1087 \u1088 \u1086 \u1075 \u1088 \u1077 \u1089 \u1089 \u1072  \u1087 \u1086  \'ab\{core\}\'bb",\
            f"\uc0\u1088 \u1072 \u1079 \u1073 \u1080 \u1074 \u1082 \u1072  \'ab\{core\}\'bb \u1085 \u1072  \u1087 \u1086 \u1076 \u1087 \u1086 \u1090 \u1086 \u1082 \u1080 ",\
        ]\
        notes = [core] + random.sample(extras, k=2)\
\
    weights = [guess_weight(n) for n in notes]\
    pool = [int(total_minutes * w / sum(weights)) for w in weights]\
    # \uc0\u1082 \u1086 \u1088 \u1088 \u1077 \u1082 \u1090 \u1080 \u1088 \u1086 \u1074 \u1082 \u1072  \u1085 \u1072  \u1088 \u1072 \u1089 \u1093 \u1086 \u1078 \u1076 \u1077 \u1085 \u1080 \u1077 \
    while sum(pool) < total_minutes: pool[pool.index(max(pool))] += 1\
    while sum(pool) > total_minutes: pool[pool.index(max(pool))] -= 1\
\
    items: List[Tuple[str,int,str,str]] = []\
    for note, chunk in zip(notes, pool):\
        subtasks = lifecycle_subtasks(note)\
        if random.random() < 0.7: subtasks.append(("\uc0\u1054 \u1090 \u1074 \u1077 \u1090 \u1099  \u1085 \u1072  \u1087 \u1080 \u1089 \u1100 \u1084 \u1072  \u1087 \u1086  \u1090 \u1077 \u1084 \u1077 ", 12, "admin"))\
        if random.random() < 0.5: subtasks.append(("\uc0\u1057 \u1080 \u1085 \u1082 /\u1087 \u1077 \u1088 \u1077 \u1087 \u1080 \u1089 \u1082 \u1072  \u1074  \u1095 \u1072 \u1090 \u1077 ", 10, "admin"))\
        sized = clamp_total([(t,d) for (t,d,_) in subtasks], chunk)\
        kind_map = \{t:k for (t,_,k) in subtasks\}\
        for title, mins in sized:\
            items.append((title, mins, kind_map.get(title,"work"), note))\
    return items\
\
def make_schedule(items: List[Tuple[str,int,str,str]],\
                  day_start: str, day_end: str, seed: int,\
                  lunch_time: str = "13:00") -> List[Block]:\
    random.seed(seed)\
    start_dt = datetime.strptime(day_start, "%H:%M")\
    end_dt   = datetime.strptime(day_end, "%H:%M")\
    total = int((end_dt - start_dt).total_seconds() // 60)\
\
    lunch_len = random.choice([30,35,40,45])\
    lunch_start = datetime.combine(start_dt.date(), datetime.strptime(lunch_time,"%H:%M").time())\
    lunch = Block(lunch_start, lunch_start+timedelta(minutes=lunch_len), "\uc0\u1055 \u1077 \u1088 \u1077 \u1088 \u1099 \u1074  \u1085 \u1072  \u1086 \u1073 \u1077 \u1076 ", "\u1087 \u1077 \u1088 \u1077 \u1079 \u1072 \u1088 \u1103 \u1076 \u1082 \u1072 ", "\'97", "break")\
\
    minutes_for_work = total - lunch_len\
    op_len = random.randint(10,20)\
    minutes_for_work -= op_len\
\
    current = sum(m for _,m,_,_ in items)\
    if current != minutes_for_work:\
        sized = clamp_total([(t,m) for (t,m,_,_) in items], minutes_for_work)\
        # \uc0\u1074 \u1086 \u1089 \u1089 \u1090 \u1072 \u1085 \u1086 \u1074 \u1080 \u1084  kind/src\
        def find_attr(title, idx):\
            for (tt,mm,kk,ss) in items:\
                if tt == title:\
                    return (kk, ss)\
            return ("work","")\
        rebuilt=[]\
        for (t,m) in sized:\
            k,s = find_attr(t,0)\
            rebuilt.append((t,m,k,s))\
        items = rebuilt\
\
    # \uc0\u1088 \u1072 \u1079 \u1083 \u1086 \u1078 \u1080 \u1084  \u1091 \u1089 \u1083 \u1086 \u1074 \u1085 \u1086  \u1085 \u1072  \u1076 \u1086 /\u1087 \u1086 \u1089 \u1083 \u1077  \u1086 \u1073 \u1077 \u1076 \u1072 \
    before, after = [], []\
    for it in items:\
        title = it[0].lower()\
        if any(k in title for k in ["\uc0\u1089 \u1086 \u1079 \u1074 \u1086 \u1085 ","\u1074 \u1089 \u1090 \u1088 \u1077 \u1095 ","\u1089 \u1080 \u1085 \u1082 ","call","\u1080 \u1085 \u1090 \u1077 \u1088 \u1074 \u1100 \u1102 "]) and sum(m for _,m,_,_ in before) <= sum(m for _,m,_,_ in after):\
            before.append(it)\
        else:\
            (after if random.random()<0.5 else before).append(it)\
\
    # \uc0\u1074 \u1099 \u1089 \u1090 \u1088 \u1072 \u1080 \u1074 \u1072 \u1077 \u1084  \u1090 \u1072 \u1081 \u1084 \u1083 \u1072 \u1081 \u1085 \
    cursor = start_dt\
    timeline: List[Block] = []\
\
    def place(seq: List[Tuple[str,int,str,str]], until: datetime):\
        nonlocal cursor, timeline\
        for (title, mins, kind, src) in seq:\
            end = min(until, cursor + timedelta(minutes=mins))\
            dur = int((end - cursor).total_seconds() // 60)\
            if dur < 10: \
                continue\
            timeline.append(Block(cursor, end, title, f"\uc0\u1048 \u1089 \u1090 \u1086 \u1095 \u1085 \u1080 \u1082 : \'ab\{src\}\'bb", src, "work" if kind=="work" else "admin"))\
            cursor = end\
            # \uc0\u1084 \u1080 \u1082 \u1088 \u1086 \u1087 \u1072 \u1091 \u1079 \u1091  \u1074 \u1089 \u1090 \u1072 \u1074 \u1080 \u1084  \u1087 \u1086 \u1079 \u1078 \u1077 \
\
    # \uc0\u1076 \u1086  \u1086 \u1073 \u1077 \u1076 \u1072 \
    place(before, lunch.start)\
    # \uc0\u1077 \u1089 \u1083 \u1080  \u1086 \u1089 \u1090 \u1072 \u1083 \u1086 \u1089 \u1100  \u1086 \u1082 \u1085 \u1086  \'97 \'ab\u1086 \u1087 \u1077 \u1088 \u1072 \u1094 \u1080 \u1086 \u1085 \u1082 \u1072 \'bb\
    if cursor + timedelta(minutes=10) < lunch.start:\
        op = Block(cursor, min(lunch.start, cursor+timedelta(minutes=op_len)),\
                   "\uc0\u1054 \u1087 \u1077 \u1088 \u1072 \u1094 \u1080 \u1086 \u1085 \u1082 \u1072  \u1076 \u1085 \u1103 ", "\u1074 \u1093 \u1086 \u1076 \u1103 \u1097 \u1080 \u1077 , \u1089 \u1083 \u1101 \u1082 , \u1087 \u1083 \u1072 \u1085  \u1085 \u1072  \u1074 \u1090 \u1086 \u1088 \u1091 \u1102  \u1087 \u1086 \u1083 \u1086 \u1074 \u1080 \u1085 \u1091 ", "\'97", "admin")\
        timeline.append(op)\
        cursor = op.end\
    # \uc0\u1087 \u1086 \u1076 \u1088 \u1086 \u1074 \u1085 \u1103 \u1077 \u1084  \u1076 \u1086  \u1085 \u1072 \u1095 \u1072 \u1083 \u1072  \u1086 \u1073 \u1077 \u1076 \u1072  \u1087 \u1072 \u1091 \u1079 \u1086 \u1081 \
    if cursor < lunch.start and (lunch.start - cursor).total_seconds() >= 60*5:\
        timeline.append(Block(cursor, lunch.start, "\uc0\u1050 \u1086 \u1088 \u1086 \u1090 \u1082 \u1072 \u1103  \u1087 \u1072 \u1091 \u1079 \u1072 ", "\u1087 \u1086 \u1076 \u1075 \u1086 \u1090 \u1086 \u1074 \u1082 \u1072  \u1082  \u1086 \u1073 \u1077 \u1076 \u1091 ", "\'97", "break"))\
    # \uc0\u1086 \u1073 \u1077 \u1076 \
    timeline.append(lunch)\
    cursor = lunch.end\
\
    # \uc0\u1087 \u1086 \u1089 \u1083 \u1077  \u1086 \u1073 \u1077 \u1076 \u1072 \
    place(after, end_dt)\
    # \uc0\u1079 \u1072 \u1074 \u1077 \u1088 \u1096 \u1077 \u1085 \u1080 \u1077  \u1076 \u1085 \u1103 , \u1077 \u1089 \u1083 \u1080  \u1086 \u1089 \u1090 \u1072 \u1083 \u1086 \u1089 \u1100  \u1084 \u1077 \u1089 \u1090 \u1086 \
    if cursor + timedelta(minutes=10) <= end_dt:\
        timeline.append(Block(cursor, end_dt, "\uc0\u1047 \u1072 \u1074 \u1077 \u1088 \u1096 \u1077 \u1085 \u1080 \u1077  \u1076 \u1085 \u1103 ", "\u1080 \u1090 \u1086 \u1075 \u1080 , \u1090 \u1080 \u1082 \u1077 \u1090 \u1099 , \u1087 \u1083 \u1072 \u1085  \u1085 \u1072  \u1079 \u1072 \u1074 \u1090 \u1088 \u1072 ", "\'97", "admin"))\
        cursor = end_dt\
\
    # \uc0\u1084 \u1080 \u1082 \u1088 \u1086 \u1087 \u1072 \u1091 \u1099  \u1084 \u1077 \u1078 \u1076 \u1091  \u1089 \u1086 \u1089 \u1077 \u1076 \u1085 \u1080 \u1084 \u1080  \u1088 \u1072 \u1073 \u1086 \u1095 \u1080 \u1084 \u1080  \u1073 \u1083 \u1086 \u1082 \u1072 \u1084 \u1080 \
    with_breaks=[]\
    for i,b in enumerate(timeline):\
        with_breaks.append(b)\
        if i < len(timeline)-1 and b.kind!="break" and timeline[i+1].kind!="break":\
            gap = random.randint(4,7)\
            # \uc0\u1074 \u1089 \u1090 \u1072 \u1074 \u1080 \u1084  \u1087 \u1072 \u1091 \u1079 \u1091  \u1090 \u1086 \u1083 \u1100 \u1082 \u1086  \u1077 \u1089 \u1083 \u1080  \u1085 \u1077  \u1079 \u1072 \u1077 \u1076 \u1077 \u1084  \u1085 \u1072  \u1089 \u1083 \u1077 \u1076 \u1091 \u1102 \u1097 \u1080 \u1081  \u1073 \u1083 \u1086 \u1082 \
            if b.end + timedelta(minutes=gap) <= timeline[i+1].start:\
                with_breaks.append(Block(b.end, b.end+timedelta(minutes=gap),\
                                         "\uc0\u1052 \u1080 \u1082 \u1088 \u1086 \u1087 \u1072 \u1091 \u1079 \u1072 /\u1082 \u1086 \u1085 \u1090 \u1077 \u1082 \u1089 \u1090 -\u1089 \u1074 \u1080 \u1090 \u1095 ", "\u1074 \u1089 \u1090 \u1072 \u1090 \u1100 , \u1074 \u1086 \u1076 \u1072 , \u1087 \u1077 \u1088 \u1077 \u1082 \u1083 \u1102 \u1095 \u1077 \u1085 \u1080 \u1077 ", "\'97","break"))\
    # \uc0\u1089 \u1082 \u1083 \u1077 \u1081 \u1082 \u1072  \u1086 \u1076 \u1080 \u1085 \u1072 \u1082 \u1086 \u1074 \u1099 \u1093  \u1087 \u1072 \u1091 \u1079 \
    merged=[]\
    for b in sorted(with_breaks, key=lambda x: x.start):\
        if merged and merged[-1].end == b.start and merged[-1].title==b.title and merged[-1].kind==b.kind:\
            merged[-1].end = b.end\
        else:\
            merged.append(b)\
    return merged\
\
# ---------- \uc0\u1055 \u1086 \u1095 \u1072 \u1089 \u1086 \u1074 \u1099 \u1077  \u1073 \u1083 \u1086 \u1082 \u1080  ----------\
def split_into_hour_buckets(blocks: List[Block], start: str, end: str) -> Dict[str, List[Dict]]:\
    """\uc0\u1056 \u1072 \u1079 \u1073 \u1080 \u1074 \u1072 \u1077 \u1090  \u1088 \u1072 \u1089 \u1087 \u1080 \u1089 \u1072 \u1085 \u1080 \u1077  \u1085 \u1072  \'ab10:00\'9611:00\'bb, \'ab11:00\'9612:00\'bb, ... \
       \uc0\u1042 \u1085 \u1091 \u1090 \u1088 \u1080  \u1095 \u1072 \u1089 \u1072  \'97 \u1089 \u1087 \u1080 \u1089 \u1086 \u1082  \u1079 \u1072 \u1076 \u1072 \u1095  \u1089  \u1076 \u1083 \u1080 \u1090 \u1077 \u1083 \u1100 \u1085 \u1086 \u1089 \u1090 \u1100 \u1102  \u1074  \u1084 \u1080 \u1085 \u1091 \u1090 \u1072 \u1093 . \u1044 \u1083 \u1080 \u1085 \u1085 \u1099 \u1077  \u1079 \u1072 \u1076 \u1072 \u1095 \u1080  \u1087 \u1088 \u1086 \u1076 \u1086 \u1083 \u1078 \u1072 \u1102 \u1090 \u1089 \u1103  \u1074  \u1089 \u1083 \u1077 \u1076 \u1091 \u1102 \u1097 \u1080 \u1081  \u1095 \u1072 \u1089 ."""\
    start_dt = datetime.strptime(start, "%H:%M")\
    end_dt   = datetime.strptime(end, "%H:%M")\
    buckets: Dict[str, List[Dict]] = \{\}\
    cur = start_dt\
    while cur < end_dt:\
        nxt = cur + timedelta(hours=1)\
        key = f"\{cur.strftime('%H:%M')\}\'96\{nxt.strftime('%H:%M')\}"\
        buckets[key] = []\
        # \uc0\u1088 \u1077 \u1078 \u1077 \u1084  \u1073 \u1083 \u1086 \u1082 \u1080 , \u1087 \u1086 \u1087 \u1072 \u1076 \u1072 \u1102 \u1097 \u1080 \u1077  \u1074  \u1101 \u1090 \u1086 \u1090  \u1095 \u1072 \u1089 \
        for b in blocks:\
            s = max(b.start, cur)\
            e = min(b.end, nxt)\
            if e > s:\
                buckets[key].append(\{\
                    "title": b.title,\
                    "kind": b.kind,\
                    "source": b.source_note,\
                    "start_in_hour": s.strftime("%H:%M"),\
                    "end_in_hour": e.strftime("%H:%M"),\
                    "minutes": int((e - s).total_seconds() // 60),\
                \})\
        cur = nxt\
    return buckets\
\
def to_dataframe(blocks: List[Block]) -> pd.DataFrame:\
    return pd.DataFrame([b.to_dict() for b in blocks])\
\
# ---------- UI ----------\
st.set_page_config(page_title="\uc0\u1056 \u1072 \u1073 \u1086 \u1095 \u1080 \u1081  \u1076 \u1077 \u1085 \u1100  10\'9619 \'97 \u1056 \u1072 \u1089 \u1096 \u1080 \u1088 \u1080 \u1090 \u1077 \u1083 \u1100  \u1079 \u1072 \u1084 \u1077 \u1090 \u1086 \u1082 ", page_icon="\u55357 \u56787 \u65039 ", layout="wide")\
\
st.title("\uc0\u55357 \u56787 \u65039  \u1056 \u1072 \u1089 \u1096 \u1080 \u1088 \u1080 \u1090 \u1077 \u1083 \u1100  \u1079 \u1072 \u1084 \u1077 \u1090 \u1086 \u1082  \u8594  \u1087 \u1086 \u1095 \u1072 \u1089 \u1086 \u1074 \u1086 \u1077  \u1088 \u1072 \u1089 \u1087 \u1080 \u1089 \u1072 \u1085 \u1080 \u1077  (10\'9619)")\
\
with st.sidebar:\
    st.header("\uc0\u1053 \u1072 \u1089 \u1090 \u1088 \u1086 \u1081 \u1082 \u1080 ")\
    start = st.text_input("\uc0\u1053 \u1072 \u1095 \u1072 \u1083 \u1086  \u1076 \u1085 \u1103  (\u1063 \u1063 :\u1052 \u1052 )", value=DEFAULT_START)\
    end   = st.text_input("\uc0\u1050 \u1086 \u1085 \u1077 \u1094  \u1076 \u1085 \u1103  (\u1063 \u1063 :\u1052 \u1052 )", value=DEFAULT_END)\
    seed  = st.number_input("Seed (\uc0\u1074 \u1086 \u1089 \u1087 \u1088 \u1086 \u1080 \u1079 \u1074 \u1086 \u1076 \u1080 \u1084 \u1086 \u1089 \u1090 \u1100 )", value=42, step=1)\
    enrich_if_few = st.checkbox("\uc0\u1053 \u1072 \u1089 \u1099 \u1097 \u1072 \u1090 \u1100 , \u1077 \u1089 \u1083 \u1080  \u1079 \u1072 \u1076 \u1072 \u1095  \u1084 \u1072 \u1083 \u1086 ", value=True)\
    use_typical = st.checkbox("\uc0\u1044 \u1086 \u1073 \u1072 \u1074 \u1080 \u1090 \u1100  \u1090 \u1080 \u1087 \u1080 \u1095 \u1085 \u1099 \u1081  \u1085 \u1072 \u1073 \u1086 \u1088  \u1079 \u1072 \u1076 \u1072 \u1095  \u1080 \u1089 \u1089 \u1083 \u1077 \u1076 \u1086 \u1074 \u1072 \u1090 \u1077 \u1083 \u1103 ", value=False)\
    lunch_time = st.text_input("\uc0\u1042 \u1088 \u1077 \u1084 \u1103  \u1086 \u1073 \u1077 \u1076 \u1072  (\u1063 \u1063 :\u1052 \u1052 )", value="13:00")\
\
st.subheader("\uc0\u1050 \u1086 \u1088 \u1086 \u1090 \u1082 \u1080 \u1077  \u1079 \u1072 \u1084 \u1077 \u1090 \u1082 \u1080 ")\
example = "\uc0\u1089 \u1086 \u1079 \u1074 \u1086 \u1085  \u1089  \u1082 \u1083 \u1080 \u1077 \u1085 \u1090 \u1086 \u1084 ; \u1086 \u1090 \u1095 \u1105 \u1090  \u1087 \u1086  \u1087 \u1086 \u1083 \u1077 \u1074 \u1086 \u1084 \u1091  \u1101 \u1090 \u1072 \u1087 \u1091 ; \u1087 \u1080 \u1089 \u1100 \u1084 \u1072  \u1087 \u1086 \u1076 \u1088 \u1103 \u1076 \u1095 \u1080 \u1082 \u1091 "\
notes_text = st.text_area("\uc0\u1055 \u1077 \u1088 \u1077 \u1095 \u1080 \u1089 \u1083 \u1080 \u1090 \u1077  \u1095 \u1077 \u1088 \u1077 \u1079  ; \u1080 \u1083 \u1080  \u1089  \u1085 \u1086 \u1074 \u1086 \u1081  \u1089 \u1090 \u1088 \u1086 \u1082 \u1080 ",\
                          value=example, height=120)\
\
if use_typical:\
    preset = "\\n".join(typical_researcher_tasks())\
    st.info("\uc0\u1044 \u1086 \u1073 \u1072 \u1074 \u1083 \u1077 \u1085  \u1087 \u1088 \u1077 \u1089 \u1077 \u1090  \u1090 \u1080 \u1087 \u1080 \u1095 \u1085 \u1099 \u1093  \u1079 \u1072 \u1076 \u1072 \u1095  \u1080 \u1089 \u1089 \u1083 \u1077 \u1076 \u1086 \u1074 \u1072 \u1090 \u1077 \u1083 \u1103  (\u1084 \u1086 \u1078 \u1077 \u1090 \u1077  \u1086 \u1090 \u1088 \u1077 \u1076 \u1072 \u1082 \u1090 \u1080 \u1088 \u1086 \u1074 \u1072 \u1090 \u1100  \u1085 \u1080 \u1078 \u1077 ).")\
    notes_text = (notes_text + "\\n" + preset).strip()\
\
col_run, col_export = st.columns([1,1])\
with col_run:\
    if st.button("\uc0\u1057 \u1092 \u1086 \u1088 \u1084 \u1080 \u1088 \u1086 \u1074 \u1072 \u1090 \u1100  \u1088 \u1072 \u1089 \u1087 \u1080 \u1089 \u1072 \u1085 \u1080 \u1077 ", use_container_width=True):\
        try:\
            notes = parse_notes(notes_text)\
            total = minutes_between(start, end)\
            items = expand_notes(notes, total_minutes=total, seed=int(seed), enrich_if_few=enrich_if_few)\
            blocks = make_schedule(items, start, end, seed=int(seed), lunch_time=lunch_time)\
\
            # \uc0\u1058 \u1072 \u1073 \u1083 \u1080 \u1095 \u1085 \u1099 \u1081  \u1074 \u1080 \u1076 \
            st.subheader("\uc0\u1051 \u1080 \u1085 \u1077 \u1081 \u1085 \u1086 \u1077  \u1088 \u1072 \u1089 \u1087 \u1080 \u1089 \u1072 \u1085 \u1080 \u1077 ")\
            df = to_dataframe(blocks)\
            st.dataframe(df, use_container_width=True, hide_index=True)\
\
            # \uc0\u1055 \u1086 \u1095 \u1072 \u1089 \u1086 \u1074 \u1099 \u1077  \u1073 \u1083 \u1086 \u1082 \u1080 \
            st.subheader("\uc0\u1055 \u1086 \u1095 \u1072 \u1089 \u1086 \u1074 \u1099 \u1077  \u1073 \u1083 \u1086 \u1082 \u1080  (\u1079 \u1072 \u1076 \u1072 \u1095 \u1080  \u1074 \u1085 \u1091 \u1090 \u1088 \u1080  \u1082 \u1072 \u1078 \u1076 \u1086 \u1075 \u1086  \u1095 \u1072 \u1089 \u1072 )")\
            buckets = split_into_hour_buckets(blocks, start, end)\
            for hour, items in buckets.items():\
                with st.expander(hour, expanded=True):\
                    if not items:\
                        st.write("\'97")\
                    else:\
                        hour_df = pd.DataFrame(items)\
                        st.dataframe(hour_df, use_container_width=True, hide_index=True)\
\
            # \uc0\u1057 \u1074 \u1086 \u1076 \u1082 \u1072 \
            work_min = sum(b.duration_min() for b in blocks if b.kind in ("work","admin"))\
            break_min = sum(b.duration_min() for b in blocks if b.kind == "break")\
            st.success(f"\uc0\u1048 \u1090 \u1086 \u1075 \u1086 : \{work_min\} \u1084 \u1080 \u1085  \u1088 \u1072 \u1073 \u1086 \u1090 \u1099 , \{break_min\} \u1084 \u1080 \u1085  \u1087 \u1077 \u1088 \u1077 \u1088 \u1099 \u1074 \u1086 \u1074 ")\
\
            # \uc0\u1069 \u1082 \u1089 \u1087 \u1086 \u1088 \u1090 \
            payload_json = json.dumps([b.to_dict() for b in blocks], ensure_ascii=False, indent=2)\
            st.download_button("\uc0\u1057 \u1082 \u1072 \u1095 \u1072 \u1090 \u1100  JSON", data=payload_json.encode("utf-8"),\
                               file_name="schedule.json", mime="application/json")\
\
            csv_bytes = df.to_csv(index=False).encode("utf-8")\
            st.download_button("\uc0\u1057 \u1082 \u1072 \u1095 \u1072 \u1090 \u1100  CSV (\u1074 \u1089 \u1077  \u1073 \u1083 \u1086 \u1082 \u1080 )", data=csv_bytes,\
                               file_name="schedule.csv", mime="text/csv")\
\
        except Exception as e:\
            st.error(f"\uc0\u1054 \u1096 \u1080 \u1073 \u1082 \u1072 : \{e\}")\
\
with col_export:\
    st.markdown("""\
**\uc0\u1050 \u1072 \u1082  \u1101 \u1090 \u1086  \u1088 \u1072 \u1073 \u1086 \u1090 \u1072 \u1077 \u1090 :**\
- \uc0\u1042 \u1074 \u1086 \u1076 \u1080 \u1090 \u1077  \u1082 \u1086 \u1088 \u1086 \u1090 \u1082 \u1080 \u1077  \u1079 \u1072 \u1084 \u1077 \u1090 \u1082 \u1080  (1\'968 \u1087 \u1091 \u1085 \u1082 \u1090 \u1086 \u1074 ).  \
- \uc0\u1040 \u1083 \u1075 \u1086 \u1088 \u1080 \u1090 \u1084  \u1088 \u1072 \u1079 \u1074 \u1086 \u1088 \u1072 \u1095 \u1080 \u1074 \u1072 \u1077 \u1090  \u1080 \u1093  \u1074  \u1085 \u1072 \u1073 \u1086 \u1088  \u1087 \u1086 \u1076 \u1079 \u1072 \u1076 \u1072 \u1095  (\u1087 \u1083 \u1072 \u1085 \u1080 \u1088 \u1086 \u1074 \u1072 \u1085 \u1080 \u1077  \u8594  \u1087 \u1086 \u1076 \u1075 \u1086 \u1090 \u1086 \u1074 \u1082 \u1072  \u8594  \u1086 \u1089 \u1085 \u1086 \u1074 \u1085 \u1072 \u1103  \u1088 \u1072 \u1073 \u1086 \u1090 \u1072  \u8594  \u1092 \u1080 \u1082 \u1089 \u1072 \u1094 \u1080 \u1103  \u1088 \u1077 \u1079 \u1091 \u1083 \u1100 \u1090 \u1072 \u1090 \u1086 \u1074 ), \u1076 \u1086 \u1073 \u1072 \u1074 \u1083 \u1103 \u1077 \u1090  \'ab\u1086 \u1087 \u1077 \u1088 \u1072 \u1094 \u1080 \u1086 \u1085 \u1082 \u1091 \'bb, \u1084 \u1080 \u1082 \u1088 \u1086 \u1087 \u1072 \u1091 \u1099  \u1080  \u1086 \u1073 \u1077 \u1076 .  \
- \uc0\u1044 \u1083 \u1080 \u1085 \u1085 \u1099 \u1077  \u1079 \u1072 \u1076 \u1072 \u1095 \u1080  \u1072 \u1074 \u1090 \u1086 \u1084 \u1072 \u1090 \u1080 \u1095 \u1077 \u1089 \u1082 \u1080  \u1087 \u1088 \u1086 \u1076 \u1086 \u1083 \u1078 \u1072 \u1102 \u1090 \u1089 \u1103  \u1074  \u1089 \u1086 \u1089 \u1077 \u1076 \u1085 \u1080 \u1093  \u1095 \u1072 \u1089 \u1072 \u1093  \u1080  \u1087 \u1086 \u1074 \u1090 \u1086 \u1088 \u1103 \u1102 \u1090 \u1089 \u1103  \u1074  \u1087 \u1086 \u1095 \u1072 \u1089 \u1086 \u1074 \u1099 \u1093  \u1073 \u1083 \u1086 \u1082 \u1072 \u1093 .  \
- \uc0\u1055 \u1077 \u1088 \u1077 \u1082 \u1083 \u1102 \u1095 \u1080 \u1090 \u1077  \'ab\u1044 \u1086 \u1073 \u1072 \u1074 \u1080 \u1090 \u1100  \u1090 \u1080 \u1087 \u1080 \u1095 \u1085 \u1099 \u1081  \u1085 \u1072 \u1073 \u1086 \u1088  \u1079 \u1072 \u1076 \u1072 \u1095  \u1080 \u1089 \u1089 \u1083 \u1077 \u1076 \u1086 \u1074 \u1072 \u1090 \u1077 \u1083 \u1103 \'bb \'97 \u1080  \u1084 \u1099  \u1076 \u1086 \u1087 \u1086 \u1083 \u1085 \u1080 \u1084  \u1074 \u1072 \u1096  \u1074 \u1074 \u1086 \u1076  \u1089 \u1090 \u1072 \u1085 \u1076 \u1072 \u1088 \u1090 \u1085 \u1086 \u1081  \'ab\u1089 \u1077 \u1090 \u1082 \u1086 \u1081 \'bb \u1072 \u1075 \u1077 \u1085 \u1090 \u1089 \u1082 \u1086 \u1075 \u1086  \u1080 \u1089 \u1089 \u1083 \u1077 \u1076 \u1086 \u1074 \u1072 \u1090 \u1077 \u1083 \u1103  (\u1087 \u1086 \u1076 \u1073 \u1086 \u1088  \u1088 \u1077 \u1089 \u1087 \u1086 \u1085 \u1076 \u1077 \u1085 \u1090 \u1086 \u1074 , \u1082 \u1086 \u1076 \u1080 \u1088 \u1086 \u1074 \u1072 \u1085 \u1080 \u1077 , \u1072 \u1085 \u1072 \u1083 \u1080 \u1079 , \u1089 \u1083 \u1072 \u1081 \u1076 \u1099 , \u1089 \u1090 \u1072 \u1090 \u1091 \u1089 \u1099  \u1080  \u1090 . \u1087 .).\
""")\
\
st.caption("\uc0\u1055 \u1086 \u1076 \u1089 \u1082 \u1072 \u1079 \u1082 \u1072 : \u1092 \u1080 \u1082 \u1089 \u1080 \u1088 \u1091 \u1081 \u1090 \u1077  seed \u1076 \u1083 \u1103  \u1087 \u1086 \u1074 \u1090 \u1086 \u1088 \u1103 \u1077 \u1084 \u1086 \u1089 \u1090 \u1080 . \u1055 \u1088 \u1080  \u1078 \u1077 \u1083 \u1072 \u1085 \u1080 \u1080  \u1086 \u1073 \u1085 \u1086 \u1074 \u1083 \u1103 \u1081 \u1090 \u1077  seed, \u1095 \u1090 \u1086 \u1073 \u1099  \u1087 \u1086 \u1083 \u1091 \u1095 \u1080 \u1090 \u1100  \u1076 \u1088 \u1091 \u1075 \u1091 \u1102  \u1088 \u1077 \u1072 \u1083 \u1080 \u1089 \u1090 \u1080 \u1095 \u1085 \u1091 \u1102  \u1088 \u1072 \u1089 \u1082 \u1083 \u1072 \u1076 \u1082 \u1091  \u1076 \u1083 \u1080 \u1090 \u1077 \u1083 \u1100 \u1085 \u1086 \u1089 \u1090 \u1077 \u1081 .")\
\
}