"""Bulls and Cows game engine; repeated digits count only once per occurrence."""
from collections import Counter
from dataclasses import dataclass, field
import random
import re

CANDIDATES=tuple(str(n) for n in range(1000,10000))


def valid_number(value):
    return isinstance(value,str) and re.fullmatch(r"[1-9][0-9]{3}",value) is not None


def score(secret,guess):
    if not valid_number(secret) or not valid_number(guess):
        raise ValueError("Enter four digits, with no leading zero.")
    bulls=sum(a==b for a,b in zip(secret,guess))
    total=sum((Counter(secret)&Counter(guess)).values())
    return bulls,total-bulls


@dataclass
class Attempt:
    player:str
    guess:str
    bulls:int
    cows:int
    points:int


@dataclass
class Player:
    name:str
    computer:bool=False
    points:int=0
    remaining:list[str]=field(default_factory=lambda:list(CANDIDATES))

    def choose(self):
        if not self.remaining:
            raise RuntimeError("No possible number remains.")
        return self.remaining[len(self.remaining)//2]

    def observe(self,guess,result):
        self.remaining=[candidate for candidate in self.remaining if score(candidate,guess)==result]


class Game:
    def __init__(self,names,computer=False,secret=None,rng=None):
        names=[name.strip() for name in names]
        if not 1<=len(names)<=8 or any(not name or len(name)>24 for name in names):
            raise ValueError("Use one to eight names, each 1–24 characters.")
        if len({n.casefold() for n in names})!=len(names):
            raise ValueError("Player names must be distinct.")
        if computer and (len(names)!=1 or names[0].casefold()=="computer"):
            raise ValueError("Computer mode requires one human with a different name.")
        self.rng=rng or random.SystemRandom()
        self.players=[Player(name) for name in names]
        if computer:self.players.append(Player("Computer",True))
        self.round=0
        self.history=[]
        self.winners=[]
        self.new_round(secret)

    @property
    def current(self):
        return self.players[self.turn]

    def new_round(self,secret=None):
        if self.round and not self.winner:
            raise ValueError("Finish the current round first.")
        if secret is not None and not valid_number(secret):
            raise ValueError("Invalid secret.")
        self.secret=secret or self.rng.choice(CANDIDATES)
        self.turn=(self.round%len(self.players))
        self.round+=1
        self.winner=None
        self.attempts=[]
        for p in self.players:p.remaining=list(CANDIDATES)

    def guess(self,value):
        if self.winner:raise ValueError("Round is already complete.")
        player=self.current
        result=score(self.secret,value)
        bulls,cows=result
        points=2*bulls+cows
        attempt=Attempt(player.name,value,bulls,cows,points)
        player.points+=points
        self.attempts.append(attempt)
        if player.computer:player.observe(value,result)
        if bulls==4:
            self.winner=player.name
            self.winners.append(self.winner)
            self.history.append(tuple(self.attempts))
        else:self.turn=(self.turn+1)%len(self.players)
        return attempt

    def advance_computer(self):
        if not self.winner and self.current.computer:
            return self.guess(self.current.choose())
        return None
