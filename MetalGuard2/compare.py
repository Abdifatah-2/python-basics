"""Exploratory supervised model for the benchmark geometry only."""
import csv
from pathlib import Path
import sys
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from benchmark import read_image, ROOT
from detector import describe


def run(folder, dest):
    with (ROOT/'comparison.csv').open() as f:
        rows = list(csv.DictReader(f))
    if len(set(r['sha256'] for r in rows)) != len(rows):
        raise ValueError('Duplicate images')
    data = np.array([describe(read_image(folder,r)) for r in rows])
    truth = np.array([r['name'].split('_')[0] for r in rows])
    train = np.array([r['split']=='train' for r in rows])
    model = ExtraTreesClassifier(n_estimators=300,random_state=8,class_weight='balanced')
    model.fit(data[train], truth[train])
    proba = model.predict_proba(data[~train])
    scores = 1-proba[:,list(model.classes_).index('good')]
    dest.parent.mkdir(exist_ok=True, parents=True)
    with dest.open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['file','truth','non_good_vote','decision'])
        for row,score in zip([r for r in rows if r['split']=='test'],scores):
            writer.writerow([row['name'],row['name'].split('_')[0],score,
                             'FLAG' if score >= .5 else 'CLEAR'])
    print('Train',sum(train),'Test',sum(~train))
    for label in sorted(set(truth)):
        group = scores[truth[~train]==label]
        print(label,'flagged',sum(group>=.5),'of',len(group))


if __name__ == '__main__':
    run(Path(sys.argv[1]),Path('local/comparison-results.csv'))
