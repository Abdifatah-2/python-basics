"""Rank English or Chinese manual sections and show matching source lines."""
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from common import require
import re

sample = """Training manual / Fleet 07

Trip history
Open the Trips tab to review recently completed journeys. Select a trip to see its mileage.
行程记录显示每次行程的里程。

Service records
The service history is under Vehicle > Records. Choose Export to download the maintenance log.
打开车辆记录，选择导出保养记录。

Instrument panel
The display brightness slider is located under Settings > Display.
在设置中选择显示，调整屏幕亮度。"""
hint = "Search text or Markdown. Separate sections with blank lines. Try “屏幕亮度” or “maintenance log”."
parameter = "Where can I export service history?"


def tokens(text):
    for word in re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]+",text.lower()):
        if word[0].isascii():
            if word not in ENGLISH_STOP_WORDS:
                yield word
        elif len(word)==1:
            yield word
        else:
            yield from (word[i:i+2] for i in range(len(word)-1))


def run(data, option, **_):
    require(0<len(option.strip())<=500 and 0<len(data)<=500000,"Enter a query up to 500 characters and a manual up to 500,000 characters")
    chunks=[]
    for part in re.finditer(r"[^\n]+(?:\n(?!\s*\n)[^\n]+)*",data):
        for i in range(0,len(part[0]),900):
            section=part[0][i:i+900]
            if section.strip():
                chunks.append((part.start()+i,section))
    require(chunks and len(chunks)<=10000,"Use 1 to 10,000 passages")
    v=TfidfVectorizer(analyzer=tokens)
    index=v.fit_transform(s for _,s in chunks)
    scores=(index@v.transform([option]).T).toarray().ravel()
    hits=[]
    for i in scores.argsort()[::-1][:5]:
        if scores[i]<=0:
            continue
        start,s=chunks[i]
        hits.append([data.count("\n",0,start)+1,round(float(scores[i]),4),s,
                     ", ".join(sorted(set(tokens(option))&set(tokens(s))))])
    return dict(metrics={"Passages":len(chunks),"Matches":int((scores>0).sum())},
                columns=["Line","Score","Source passage","Terms"],table=hits,
                note="Scores measure lexical overlap. Verify each passage in the original." if hits else "No matching terms. Try the wording in the manual.")
