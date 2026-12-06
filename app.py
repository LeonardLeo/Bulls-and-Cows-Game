"""Local pass-and-play web application for Bulls and Cows."""
from flask import Flask, render_template, request, redirect, url_for
from engine import Game


def create_app():
    app=Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"]=4096
    state={"game":None,"error":None}

    @app.get("/")
    def index():
        game=state["game"]
        error=state.pop("error",None)
        return render_template("index.html",game=game,error=error)

    @app.post("/start")
    def start():
        try:
            mode=request.form.get("mode","solo")
            names=[n.strip() for n in request.form.get("names","").split(",")]
            if mode not in {"solo","computer","multiplayer"}:
                raise ValueError("Select a valid game mode.")
            if mode=="solo" and len(names)!=1:
                raise ValueError("Solo mode requires one name.")
            if mode=="multiplayer" and len(names)<2:
                raise ValueError("Enter at least two comma-separated names.")
            state["game"]=Game(names,computer=mode=="computer")
        except ValueError as e:
            state["error"]=str(e)
        return redirect(url_for("index"))

    @app.post("/guess")
    def guess():
        game=state["game"]
        try:
            if not game:raise ValueError("Start a game first.")
            if game.current.computer and not game.winner:raise ValueError("Computer turn in progress.")
            game.guess(request.form.get("guess",""))
            game.advance_computer()
        except ValueError as e:state["error"]=str(e)
        return redirect(url_for("index"))

    @app.post("/next")
    def next_round():
        try:
            if not state["game"]:raise ValueError("Start a game first.")
            state["game"].new_round()
            state["game"].advance_computer()
        except ValueError as e:state["error"]=str(e)
        return redirect(url_for("index"))

    @app.post("/reset")
    def reset():
        state["game"]=None
        return redirect(url_for("index"))

    return app


if __name__=="__main__":
    create_app().run(host="127.0.0.1",port=8080,debug=False,threaded=False)
