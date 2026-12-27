"""Additional paired checks. No new labels are inferred."""
from metrics import *
def report():
    table=read(R/'racerf'/'paired.csv')
    groups={g:{r['task'] for r in table if r['combined']!=r[g]} for g in ['under','over']}
    u,b=groups['under'],groups['over']
    assert not any(int(r['either'])!=int(r['task'] in u|b) for r in table)
    write(R/'racerf'/'disagreements.csv',[r for r in table if int(r['either'])])
    write(R/'racerf'/'sets.csv',[dict(vs_official=sum(int(r['vs_official']) for r in table),
        vs_under=len(u),vs_over=len(b),overlap=len(u&b),union=len(u|b),only_under=len(u-b),only_over=len(b-u))])
    before,after=[{x['kernel'] for x in read(R/'faial'/'table3.csv') if x['version']==v and x['label']==x['prediction']} for v in ['pre','post']]
    write(R/'faial'/'pairs.csv',[dict(correct_both=len(before&after),all_pairs=6,publication_table3=5,
              abs_delta=abs(5-len(before&after)),correct_pre=len(before),correct_post=len(after))])
if __name__=='__main__':report()
