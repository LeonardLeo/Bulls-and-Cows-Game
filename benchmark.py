"""Measure deterministic candidate elimination on 100 seeded secrets."""
import json,random,statistics
from pathlib import Path
from engine import CANDIDATES, Player, score

def run():
    values=random.Random(42).sample(CANDIDATES,100)
    counts=[]
    for secret in values:
        player=Player("Computer",True)
        for attempts in range(1,21):
            guess=player.choose()
            feedback=score(secret,guess)
            if feedback==(4,0):
                counts.append(attempts)
                break
            player.observe(guess,feedback)
        else:raise RuntimeError("Solver exceeded benchmark limit.")
    result={"cases":len(values),"solved":len(counts),"mean_guesses":statistics.mean(counts),"median_guesses":statistics.median(counts),"max_guesses":max(counts),"distribution":{str(k):counts.count(k) for k in sorted(set(counts))}}
    Path("results").mkdir(exist_ok=True)
    Path("results/solver.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":run()
