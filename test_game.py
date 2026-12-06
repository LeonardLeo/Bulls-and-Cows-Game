import unittest
from engine import Game, Player, score
from app import create_app


class EngineTests(unittest.TestCase):
    def test_exact(self):self.assertEqual(score("1122","1122"),(4,0))
    def test_duplicate_digits(self):
        self.assertEqual(score("1122","1111"),(2,0))
        self.assertEqual(score("1122","2211"),(0,4))
        self.assertEqual(score("1234","1111"),(1,0))
    def test_invalid(self):
        for value in ["0123","１２３４","123","12345","abc4",1234]:
            with self.assertRaises(ValueError):score("1234",value)
    def test_points_and_turns(self):
        g=Game(["A","B"],secret="1234")
        g.guess("1243")
        self.assertEqual(g.players[0].points,6)
        self.assertEqual(g.current.name,"B")
        g.guess("1234")
        self.assertEqual(g.winner,"B")
        self.assertEqual(g.players[1].points,8)
        with self.assertRaises(ValueError):g.guess("1234")
        g.new_round("5555")
        self.assertEqual(g.current.name,"B")
        self.assertEqual(g.players[0].points,6)
        self.assertEqual(len(g.history),1)
    def test_invalid_names_and_early_reset(self):
        with self.assertRaises(ValueError):Game(["A","a"])
        g=Game(["A"],secret="1234")
        with self.assertRaises(ValueError):g.new_round()
    def test_candidate_solver(self):
        for secret in ["1234","9999","1000","2727","1357"]:
            p=Player("Computer",True)
            tried=set()
            for attempt in range(20):
                guess=p.choose()
                self.assertNotIn(guess,tried)
                tried.add(guess)
                result=score(secret,guess)
                if result==(4,0):break
                p.observe(guess,result)
                self.assertIn(secret,p.remaining)
            else:self.fail("Solver failed to finish")
    def test_web_flow(self):
        client=create_app().test_client()
        self.assertEqual(client.get("/").status_code,200)
        page=client.post("/start",data={"mode":"solo","names":"<Leo>"},follow_redirects=True)
        self.assertIn(b"&lt;Leo&gt;",page.data)
        self.assertNotIn(b"<Leo>",page.data)
        page=client.post("/guess",data={"guess":"0000"},follow_redirects=True)
        self.assertIn(b"no leading zero",page.data)
        page=client.post("/guess",data={"guess":"1234"},follow_redirects=True)
        self.assertIn(b"1234",page.data)
        page=client.post("/reset",follow_redirects=True)
        self.assertIn(b"Start a game",page.data)


if __name__=="__main__":unittest.main()
